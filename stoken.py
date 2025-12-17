from itsdangerous import URLSafeTimedSerializer
salt='otpverify'
secret_key='Code$code1234' #in secret_keys dont give names or dateofbirth
def endata(data):
    serialier=URLSafeTimedSerializer(secret_key)
    return serialier.dumps(data,salt=salt)
def dndata(data):
    serialier=URLSafeTimedSerializer(secret_key)
    return serialier.loads(data,salt=salt)
