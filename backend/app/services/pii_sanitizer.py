import re

class PIISanitizer:
    @staticmethod
    def sanitize(text: str) -> str:
        if not text:
            return ""
        
        # 1. Redact Email addresses
        email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
        text = re.sub(email_pattern, "[REDACTED_EMAIL]", text)

        # 2. Redact UPI IDs (e.g., name@bank, user@upi, matching letters/numbers + @ + letters)
        upi_pattern = r'\b[a-zA-Z0-9.\-_]{2,64}@[a-zA-Z]{2,32}\b'
        text = re.sub(upi_pattern, "[REDACTED_UPI_ID]", text)

        # 3. Redact IFSC codes (4 letters, 0, then 6 alphanumeric characters)
        ifsc_pattern = r'\b[A-Z]{4}0[A-Z0-9]{6}\b'
        text = re.sub(ifsc_pattern, "[REDACTED_IFSC_CODE]", text)

        # 4. Redact Account numbers / Card numbers (numeric sequences of 9 to 18 digits)
        # We look for numeric blocks that might represent account/card details
        account_pattern = r'\b\d{9,18}\b'
        text = re.sub(account_pattern, "[REDACTED_ACCOUNT_NUMBER]", text)

        # 5. Redact standard phone numbers (like +91-XXXXX-XXXXX or 10 digit phone numbers)
        phone_pattern = r'\b(?:\+?\d{1,3}[- ]?)?\(?\d{3}\)?[- ]?\d{3}[- ]?\d{4}\b'
        text = re.sub(phone_pattern, "[REDACTED_PHONE_NUMBER]", text)

        return text
