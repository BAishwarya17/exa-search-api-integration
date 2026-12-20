import os
from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
from app import app, _windows

client = TestClient(app)

def setup_function():
    _windows.clear()

def test_health():
    assert client.get('/health').json() == {'status':'ok'}

def test_authentication():
    with patch.dict(os.environ, {'CLIENT_API_KEY':'local-test', 'EXA_API_KEY':'dummy'}):
        assert client.post('/search', json={'query':'research query'}).status_code == 401

def test_validated_inputs():
    with patch.dict(os.environ, {'CLIENT_API_KEY':'local-test', 'EXA_API_KEY':'dummy'}):
        assert client.post('/search', headers={'x-client-key':'local-test'}, json={'query':'x'}).status_code == 422

def test_search_with_mocked_exa():
    def responder(req):
        assert req.url.path == '/search'
        assert req.headers['x-api-key'] == 'dummy'
        return httpx.Response(200, json={'results':[{'title':'Sample','url':'https://example.org','highlights':['Evidence']}]})
    original = httpx.AsyncClient
    def factory(*args, **kwargs):
        return original(*args, transport=httpx.MockTransport(responder), **kwargs)
    with patch.dict(os.environ, {'CLIENT_API_KEY':'local-test', 'EXA_API_KEY':'dummy'}), patch('app.httpx.AsyncClient', side_effect=factory):
        response = client.post('/search', headers={'x-client-key':'local-test'}, json={'query':'research query'})
    assert response.status_code == 200
    assert response.json()['results'][0]['title'] == 'Sample'
