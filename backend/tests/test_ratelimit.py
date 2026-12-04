import unittest
from unittest.mock import patch, AsyncMock
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.routes import router
from app import ratelimit

class RateLimitTests(unittest.TestCase):
    def test_limit_exceeded(self):
        ratelimit.reset()
        app=FastAPI()
        app.include_router(router)
        env={"MEDJON_API_KEY":"test-only","MEDJON_RATE_LIMIT_PER_MINUTE":"2"}
        with patch.dict("os.environ",env), patch("app.services.research.literature",new_callable=AsyncMock,return_value=[]):
            client=TestClient(app)
            body={"query":"asthma","bibliographic_only":True}
            h={"X-API-Key":"test-only"}
            self.assertEqual(client.post("/research/pubmed",headers=h,json=body).status_code,200)
            self.assertEqual(client.post("/research/pubmed",headers=h,json=body).status_code,200)
            r=client.post("/research/pubmed",headers=h,json=body)
            self.assertEqual(r.status_code,429)
            self.assertEqual(r.headers["Retry-After"],"60")
        ratelimit.reset()
