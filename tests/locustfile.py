from locust import HttpUser, task, between

class Visitor(HttpUser):
    wait_time = between(0.05, 0.15)

    @task
    def recent(self):
        with self.client.get("/", catch_response=True, timeout=10) as r:
            if "Recent tickets" not in (r.text or ""):
                r.failure("Missing ticket list")
