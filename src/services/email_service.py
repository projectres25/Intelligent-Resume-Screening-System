import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class EmailService:
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", 587))
        self.sender_email = os.getenv("SENDER_EMAIL")
        self.sender_password = os.getenv("SENDER_PASSWORD")
        self.use_sendgrid = os.getenv("USE_SENDGRID", "false").lower() == "true"
        self.sendgrid_api_key = os.getenv("SENDGRID_API_KEY")
    
    def send_email_smtp(self, to_email: str, subject: str, body: str) -> bool:
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = to_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            logger.info(f"Email sent via SMTP to {to_email}")
            return True
        except Exception as e:
            logger.error(f"SMTP failed: {e}")
            return False
    
    def send_email_sendgrid(self, to_email: str, subject: str, body: str) -> bool:
        try:
            from sendgrid import SendGridAPIClient
            from sendgrid.helpers.mail import Mail
            
            message = Mail(
                from_email=self.sender_email,
                to_emails=to_email,
                subject=subject,
                plain_text_content=body
            )
            
            sg = SendGridAPIClient(self.sendgrid_api_key)
            response = sg.send(message)
            
            logger.info(f"Email sent via SendGrid to {to_email}")
            return True
        except Exception as e:
            logger.error(f"SendGrid failed: {e}")
            return False
    
    def send_email(self, to_email: str, subject: str, body: str) -> bool:
        if not self.sender_email:
            logger.error("Email credentials not configured")
            return False
        
        if self.use_sendgrid and self.sendgrid_api_key:
            return self.send_email_sendgrid(to_email, subject, body)
        elif self.sender_password:
            return self.send_email_smtp(to_email, subject, body)
        else:
            logger.error("No email method configured")
            return False
