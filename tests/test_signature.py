import hashlib,hmac
from exchange.truetrade import TrueTradeAdapter

def test_signature_shape():
    key='k';secret='s';ex=TrueTradeAdapter(key,secret)
    h=ex._signed_headers('get','/users/profile')
    payload=f"{h['X-Timestamp']}GET/users/profile"; expected=hmac.new(secret.encode(),payload.encode(),hashlib.sha256).hexdigest()
    assert h['X-Signature']==expected
