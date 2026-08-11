import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os

class EmailService:
    def __init__(self):
        from dotenv import load_dotenv
        import os
        load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env'), override=True)
        self.mock_mode = os.getenv("EMAIL_MOCK_MODE", "true").lower() == "true"
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", 587))
        self.smtp_username = os.getenv("SMTP_USERNAME")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.sender_email = os.getenv("SMTP_SENDER_EMAIL", self.smtp_username or "noreply@intelliinsight.local")
        
        # Auto-enable mock mode if credentials are missing
        if not self.smtp_username or not self.smtp_password:
            self.mock_mode = True
        
    def send_report_email(self, recipient_email: str, subject: str, html_body: str, attachment_filepath: str):
        if self.mock_mode:
            print("\n" + "="*50)
            print("📧 [MOCK EMAIL DISPATCHED] 📧")
            print(f"To: {recipient_email}")
            print(f"From: {self.sender_email}")
            print(f"Subject: {subject}")
            print(f"Attachment: {os.path.basename(attachment_filepath) if attachment_filepath else 'None'}")
            print("="*50 + "\n")
            return True

        msg = MIMEMultipart()
        msg['From'] = self.sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject
        
        # Attach body
        msg.attach(MIMEText(html_body, 'html'))
        
        # Attach file
        if attachment_filepath and os.path.exists(attachment_filepath):
            filename = os.path.basename(attachment_filepath)
            with open(attachment_filepath, "rb") as attachment:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(attachment.read())
            
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename= {filename}",
            )
            msg.attach(part)
            
        # Send Email
        try:
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_username, self.smtp_password)
            server.send_message(msg)
            server.quit()
            return True
        except Exception as e:
            raise RuntimeError(f"Failed to send email via SMTP: {e}")
