# users/utils.py
import re
from django.core.mail import send_mail
from django.conf import settings

def is_valid_email(text):
    """
    Simple check to determine if the string resembles an email address.
    """
    pattern = r'^[^@]+@[^@]+\.[^@]+$'
    return bool(re.match(pattern, text))

def send_otp_email(email_address, otp_code):
    """
    Sends the password reset OTP code via email.
    """
    subject = "EchoReads Password Reset OTP"
    message = (
        f"Hello,\n\n"
        f"We received a request to reset your password. "
        f"Your verification OTP code is: {otp_code}\n\n"
        f"This code will expire in 10 minutes. If you did not request this, please ignore this email.\n\n"
        f"Best regards,\n"
        f"The EchoReads Team"
    )
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@echoreads.com')
    
    try:
        send_mail(subject, message, from_email, [email_address], fail_silently=False)
        print(f"\n📧 [EMAIL DISPATCHED] Sent to {email_address} with OTP: {otp_code}\n")
        return True
    except Exception as e:
        print(f"\n❌ [EMAIL ERROR] Failed to send email to {email_address}: {e}\n")
        return False

def send_otp_sms(phone_number, otp_code):
    """
    Sends the password reset OTP code via SMS using Twilio.
    Falls back to console/terminal printing if Twilio is not configured.
    """
    message_body = f"Your EchoReads password reset OTP code is: {otp_code}. It will expire in 10 minutes."
    
    account_sid = getattr(settings, 'TWILIO_ACCOUNT_SID', None)
    auth_token = getattr(settings, 'TWILIO_AUTH_TOKEN', None)
    twilio_number = getattr(settings, 'TWILIO_PHONE_NUMBER', None)
    
    if account_sid and auth_token and twilio_number:
        try:
            from twilio.rest import Client
            client = Client(account_sid, auth_token)
            message = client.messages.create(
                body=message_body,
                from_=twilio_number,
                to=phone_number
            )
            print(f"\n💬 [SMS DISPATCHED] Sent to {phone_number} via Twilio. SID: {message.sid}\n")
            return True
        except Exception as e:
            print(f"\n❌ [SMS ERROR] Failed to send Twilio SMS to {phone_number}: {e}\n")
            return False
    else:
        # Fallback console printing
        print(f"\n⚠️  [MOCK SMS SEND] (Twilio not configured) To: {phone_number}\nMessage: {message_body}\n")
        return True
