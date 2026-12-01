import smtplib
from email.message import EmailMessage

msg = EmailMessage()
msg['Subject'] = 'Notification Archivage'
msg['From'] = 'omerocermo@uqam.ca'
msg['To'] = 'bonnamour.gregoire@uqam.ca'
msg.set_content('End of archivage, you can transfert to nearline.')

try:
    s = smtplib.SMTP('mail.uqam.ca', 25, timeout=10)
    s.send_message(msg)
    s.quit()
except Exception as e:
    print(f"Failed to send email: {e}")