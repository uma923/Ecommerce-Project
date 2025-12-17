import smtplib
from email.message import EmailMessage
def send_mail(to,body,subject):
    server=smtplib.SMTP_SSL('smtp.gmail.com',465)#SSL for to secure the data
    server.login('umamunakala4@gmail.com','deyz jdjv fwyy zjcr')
    msg=EmailMessage()#create a obj for EmailMessage format
    msg['FROM']='umamunakala4@gmail.com'
    msg['TO']=to
    msg['SUBJECT']=subject
    msg.set_content(body)
    server.send_message(msg)
    server.close()