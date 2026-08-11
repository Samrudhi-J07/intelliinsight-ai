import os
import smtplib
from dotenv import load_dotenv

load_dotenv()

print("="*50)
print("📧 EMAIL DIAGNOSTIC TOOL")
print("="*50)

# Check .env variables
server = os.getenv('SMTP_SERVER')
port = os.getenv('SMTP_PORT')
username = os.getenv('SMTP_USERNAME')
password = os.getenv('SMTP_PASSWORD')
sender = os.getenv('SMTP_SENDER_EMAIL')
mock = os.getenv('EMAIL_MOCK_MODE', 'true').lower()

print(f"\n📋 Configuration Check:")
print(f" Server: {server or '❌ MISSING'}")
print(f" Port: {port or '❌ MISSING'}")
print(f" Username: {username or '❌ MISSING'}")
print(f" Password: {'✅ Found' if password else '❌ MISSING'}")
print(f" Sender: {sender or '❌ MISSING'}")
print(f" Mock Mode: {mock}")

if mock == 'true':
    print("\n⚠️ MOCK MODE IS ENABLED!")
    print(" Set EMAIL_MOCK_MODE=false in .env")
    print(" Emails will only be printed to console.")

if not all([server, port, username, password, sender]):
    print("\n❌ Missing required fields in .env file!")
    print(" Please add all required fields.")

print("\n" + "="*50)
print("📧 SMTP CONNECTION TEST")
print("="*50)

try:
    print(f"\n🔌 Connecting to {server}:{port}...")
    server_conn = smtplib.SMTP(server, int(port))
    server_conn.starttls()
    print("✅ Connection successful!")
except Exception as e:
    print(f"❌ Connection failed: {e}")
    print(" Check your internet and firewall settings.")
    exit()

print("\n" + "="*50)
print("🔐 AUTHENTICATION TEST")
print("="*50)

try:
    print(f"\n🔑 Logging in as {username}...")
    server_conn.login(username, password)
    print("✅ Authentication successful!")
except Exception as e:
    print(f"❌ Authentication failed: {e}")
    print("\n💡 Common fixes:")
    print(" 1. Use App Password (not regular password)")
    print(" 2. Enable 2-Step Verification in Google")
    print(" 3. Check your email/password")
    exit()

print("\n" + "="*50)
print("📧 SEND TEST EMAIL")
print("="*50)

try:
    from email.mime.text import MIMEText
    msg = MIMEText("✅ This is a test email from IntelliInsight AI!")
    msg['Subject'] = "🔬 Diagnostic Test"
    msg['From'] = sender
    msg['To'] = username
    print(f"\n📧 Sending test email to: {username}")
    server_conn.send_message(msg)
    server_conn.quit()
    print("✅ Email sent successfully!")
    print(f"\n📧 Check your inbox (and spam folder) at {username}")
except Exception as e:
    print(f"❌ Failed to send email: {e}")

print("\n" + "="*50)
print("✅ DIAGNOSTIC COMPLETE")
print("="*50)
