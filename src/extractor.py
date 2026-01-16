import base64
import json
import io
from typing import Dict, Any, List
import PyPDF2
from docx import Document
from groq import Groq

import google.generativeai as genai

import re

class DocumentExtractor:
    """
    Handles extraction of structured data from documents (PDF, DOCX, Images)
    using Groq API (Llama 4 Maverick) or Google Gemini API.
    """
    def __init__(self, api_key: str, provider: str = "groq", gemini_api_key: str = None):
        self.provider = provider.lower()
        if self.provider == "groq":
            self.client = Groq(api_key=api_key)
            self.model_id = "meta-llama/llama-4-scout-17b-16e-instruct"
        elif self.provider == "gemini":
            if not gemini_api_key:
                raise ValueError("Gemini API Key is required for Gemini provider.")
            genai.configure(api_key=gemini_api_key)
            self.model = genai.GenerativeModel("gemini-1.5-flash")
        
        self.vision_model = "meta-llama/llama-4-scout-17b-16e-instruct"
        self.text_model = "meta-llama/llama-4-scout-17b-16e-instruct"

    def _clean_json_string(self, json_str: str) -> str:
        """
        Aggressively cleans JSON string from Llama 4 hallucinations like 'Page 1 of 1'.
        """
        # Remove "Page X of Y" or "Page X" patterns if they appear inside values or keys
        # This is risky but necessary for this specific model behavior
        # We will try to just clean the string before parsing
        
        # 1. Regex to remove "Page <digits> of <digits>"
        json_str = re.sub(r'Page\s+\d+\s+of\s+\d+', '', json_str, flags=re.IGNORECASE)
        
        # 2. Regex to remove just "Page <digits>"
        json_str = re.sub(r'Page\s+\d+', '', json_str, flags=re.IGNORECASE)
        
        # 3. Regex to remove "Page" standing alone as a word
        # Using word boundaries \b to ensure we don't kill "HomePage" or "Pageable" (unless it was a mistake)
        json_str = re.sub(r'\bPage\b', '', json_str, flags=re.IGNORECASE)
        
        return json_str

    def _encode_image(self, image_bytes: bytes) -> str:
        """Encodes image bytes to base64 string."""
        return base64.b64encode(image_bytes).decode('utf-8')

    def extract_from_pdf(self, file_bytes: bytes) -> str:
        """Extracts raw text from a PDF file."""
        text = ""
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
            for page in pdf_reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
        except Exception as e:
            return f"Error reading PDF: {str(e)}"
        return text

    def extract_from_docx(self, file_bytes: bytes) -> str:
        """Extracts raw text from a DOCX file."""
        text = ""
        try:
            doc = Document(io.BytesIO(file_bytes))
            for para in doc.paragraphs:
                text += para.text + "\n"
        except Exception as e:
            return f"Error reading DOCX: {str(e)}"
        return text

    def analyze_text(self, text: str, custom_fields: List[str] = []) -> Dict[str, Any]:
        """
        Analyzes text using Llama 3.3 to extract structured data.
        """
        field_instruction = "Analyze the text and extract ALL meaningful structured data into a flat JSON object."
        if custom_fields:
            field_instruction += f" You MUST also extract the following specific fields if present: {', '.join(custom_fields)}."
        
        json_structure = "Return a flat JSON object using descriptive keys based on the text found (e.g., 'Student Name', 'Course', 'Roll No')."
        if custom_fields:
            json_structure += f" Ensure parameters like {custom_fields} are included if found."

        if self.provider == "gemini":
            return self.analyze_text_gemini(text, custom_fields)

        prompt = f"""
        {field_instruction}
        
        Input Text:
        {text[:15000]}
        
        Instructions:
        1. Return ONLY a valid JSON object.
        2. {json_structure}
        3. INTELLIGENT MATCHING: Use the actual labels found in the text as keys where possible.
        4. NO PROSE: Output only the JSON object.
        5. DO NOT hallucinate fields. If a field like 'Amount' or 'Address' is not in the text, DO NOT include it.
        6. DO NOT include OCR artifacts like 'Page 1' or 'Page x' in keys or values.
        """

        try:
            completion = self.client.chat.completions.create(
                model=self.text_model,
                messages=[
                    {"role": "system", "content": "You are a precise data extraction assistant. Output raw JSON only. Do not hallucinate fields or add text markers like 'Page'."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
                response_format={"type": "json_object"}
            )
            raw_content = completion.choices[0].message.content
            cleaned_content = self._clean_json_string(raw_content)
            return json.loads(cleaned_content)
        except Exception as e:
            return {"error": f"Text extraction failed: {str(e)}"}

    def analyze_image(self, image_bytes: bytes, custom_fields: List[str] = []) -> Dict[str, Any]:
        """
        Analyzes an image using Llama 3.2 Vision to extract structured data.
        """
        base64_image = self._encode_image(image_bytes)
        
        field_instruction = "Analyze this image and extract ALL structured data visible on the document. Identify text labels and their corresponding values."
        if custom_fields:
            field_instruction += f" You MUST also prioritize extracting: {', '.join(custom_fields)}."
        
        json_structure = "Return a flat JSON object. Use keys that exactly match or closely describe the labels seen in the image (e.g., 'Faculty Name', 'Program Director', 'Roll No', 'Valid Upto')."
        if custom_fields:
            json_structure += f" Ensure keys for {custom_fields} are present if applicable."

        if self.provider == "gemini":
            return self.analyze_image_gemini(image_bytes, custom_fields)

        prompt = f"""
        {field_instruction}
        
        Instructions:
        1. Return ONLY a valid JSON object.
        2. NO PROSE: Do not include any text before or after the JSON.
        3. {json_structure}
        4. STRICTLY NO HALLUCINATIONS: Do NOT include fields like 'Amounts', 'Address', or 'Dates' unless they are explicitly written on the document.
        5. DO NOT hallucinate 'Page' markers or include 'Page 1', 'Page x of y' in the data.
        6. If the document is an ID card, extract Name, ID No, Course, Validity, etc.
        7. If the document is a Certificate, extract Student Name, Course Name, Signatories (names & titles), Dates, etc.
        """
        
        try:
            completion = self.client.chat.completions.create(
                model=self.vision_model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                },
                            },
                        ],
                    }
                ],
                temperature=0,
                response_format={"type": "json_object"}
            )
            raw_content = completion.choices[0].message.content
            cleaned_content = self._clean_json_string(raw_content)
            return json.loads(cleaned_content)
        except Exception as e:
            return {"error": f"Image analysis failed: {str(e)}"}

    def analyze_text_gemini(self, text: str, custom_fields: List[str] = []) -> Dict[str, Any]:
        """Analyzes text using Gemini."""
        prompt = f"Extract structured data from this text. Identify all key fields (Name, Dates, etc.). "
        if custom_fields:
            prompt += f"Also extract these specific fields: {custom_fields}. "
        prompt += f"Return ONLY JSON.\n\nText:\n{text}"
        
        try:
            response = self.model.generate_content(prompt)
            # Basic cleanup of markdown if present
            content = response.text.replace("```json", "").replace("```", "").strip()
            return json.loads(content)
        except Exception as e:
            return {"error": f"Gemini Text Error: {str(e)}"}

    def analyze_image_gemini(self, image_bytes: bytes, custom_fields: List[str] = []) -> Dict[str, Any]:
        """Analyzes image using Gemini."""
        from PIL import Image
        img = Image.open(io.BytesIO(image_bytes))
        
        prompt = "Analyze this image and extract all structured data into a JSON object. "
        if custom_fields:
            prompt += f"Ensure you include these fields: {custom_fields}. "
        prompt += "Return ONLY the JSON object, no prose or markdown."
        
        try:
            response = self.model.generate_content([prompt, img])
            content = response.text.replace("```json", "").replace("```", "").strip()
            return json.loads(content)
        except Exception as e:
            return {"error": f"Gemini Image Error: {str(e)}"}

    def extract_from_txt(self, file_bytes: bytes) -> str:
        """Extracts text from a plain text file."""
        try:
            return file_bytes.decode('utf-8')
        except UnicodeDecodeError:
            try:
                return file_bytes.decode('latin-1')
            except Exception as e:
                return f"Error reading Text file: {str(e)}"
        except Exception as e:
            return f"Error reading Text file: {str(e)}"

    def process_file(self, file_name: str, file_bytes: bytes, custom_fields: List[str] = []) -> Dict[str, Any]:
        """
        Router function to handle different file types.
        """
        ext = file_name.split('.')[-1].lower()
        
        if ext in ['jpg', 'jpeg', 'png']:
            return self.analyze_image(file_bytes, custom_fields)
        
        elif ext == 'pdf':
            text = self.extract_from_pdf(file_bytes)
            return self.analyze_text(text, custom_fields)
            
        elif ext == 'docx':
            text = self.extract_from_docx(file_bytes)
            return self.analyze_text(text, custom_fields)
            
        elif ext == 'txt':
            text = self.extract_from_txt(file_bytes)
            return self.analyze_text(text, custom_fields)
        
        else:
            return {"error": "Unsupported file format. Please upload PDF, DOCX, TXT, or Images."}
