import random
import string
from locust import HttpUser, task, between

# EXISTING_TERMS = ['веб аналитика', 'трафик', 'контент маркетинг', 'конверсия', 'показатель отказов']

def generate_random_term():
  random_id = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
  return {
    "keyword": f"term_{random_id}",
    "description": f"Test description for term_{random_id}",
  }

def generate_random_keyword():
  return f"test_{''.join(random.choices(string.ascii_lowercase + string.digits, k=6))}"

def calculate_weights():
  # 60% - получение, 30% - создание, 10% - обновление
  return (6, 3, 1)

class FastApiUser(HttpUser):
    wait_time = between(1, 3)
    GET_WEIGHT, CREATE_WEIGHT, UPDATE_WEIGHT = calculate_weights()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.terms = []

    @task(GET_WEIGHT)
    def get_all_terms(self):
        with self.client.get("/terms", catch_response=True, name="REST Get terms") as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Failed with status {response.status_code}")

    @task(CREATE_WEIGHT)
    def create_term(self):
        new_term = generate_random_term()
        keyword = new_term["keyword"]

        with self.client.post(f"/terms", json=new_term, catch_response=True, name="REST Create term") as response:
            if response.status_code == 201:
                response.success()
                self.terms.append(keyword)
            else:
                response.failure(f"Failed with status {response.status_code}")

    @task(UPDATE_WEIGHT)
    def update_term(self):
        if not self.terms:
            return

        term_to_update = random.choice(self.terms)
        update_data = {
            "keyword": term_to_update,
            "description": f"Updated description for {term_to_update}",
        }

        with self.client.put(f"/terms/{term_to_update}", json=update_data, catch_response=True, name="REST Update term") as response:
            if response.status_code == 200:
                response.success()
            elif response.status_code == 404:
                response.success()
                if term_to_update in self.terms:
                    self.terms.remove(term_to_update)
            else:
                response.failure(f"Failed with status {response.status_code}")

