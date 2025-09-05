from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from unittest.mock import patch
from core.models import ChatSession, Message

class ChatbotTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('u','u@example.com','pw')
        self.client = APIClient()
        # SimpleJWT token
        resp = self.client.post('/api/auth/token/', {'username':'u','password':'pw'}, format='json')
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.data['access']}")

    @patch('core.rag.retrieve')
    @patch('core.rag.generate_answer')
    def test_query_with_existing_doc(self, mock_gen, mock_ret):
        mock_ret.return_value = [{'title':'FAQ','chunk':'Reset password via email'}]
        mock_gen.return_value = 'You can reset via email [Source 1].'
        cs = self.client.post('/api/chats/', {'title':'help'}).data
        resp = self.client.post(f"/api/chats/{cs['id']}/messages/send", {'content':'How to reset?'}, format='json')
        self.assertIn('answer', resp.data)
        self.assertTrue(resp.data['retrieved'])

    @patch('core.rag.retrieve', return_value=[])
    @patch('core.rag.generate_answer', return_value='I could not find matching docs, but here\'s a tip...')
    def test_query_no_match(self, *_):
        cs = self.client.post('/api/chats/', {'title':'none'}).data
        resp = self.client.post(f"/api/chats/{cs['id']}/messages/send", {'content':'Weird question'}, format='json')
        self.assertIn('answer', resp.data)

    def test_latency_under_threshold(self):
        import time
        cs = self.client.post('/api/chats/', {'title':'latency'}).data
        start = time.time()
        with patch('core.rag.retrieve', return_value=[]), patch('core.rag.generate_answer', return_value='ok'):
            _ = self.client.post(f"/api/chats/{cs['id']}/messages/send", {'content':'ping'}, format='json')
        elapsed = time.time() - start
        self.assertLess(elapsed, 2.5)  # example threshold
        