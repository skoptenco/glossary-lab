import grpc
import random
import string
import time
from locust import User, task, between, events

import glossary_pb2
import glossary_pb2_grpc

def generate_random_term():
    random_id = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return {
        "keyword": f"term_{random_id}",
        "description": f"Test description for term_{random_id}",
    }


def generate_random_keyword():
    return f"test_{''.join(random.choices(string.ascii_lowercase + string.digits, k=6))}"


def create_grpc_term(term_data):
    return glossary_pb2.Term(
        keyword=term_data["keyword"],
        description=term_data["description"],
    )


class GlossaryGrpcUser(User):
    wait_time = between(1, 3)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.terms = []
        self.channel = grpc.insecure_channel('localhost:50051')
        self.stub = glossary_pb2_grpc.GlossaryStub(self.channel)

    def _send_request_metrics(self, name, func, *args, **kwargs):
        start_time = time.time()
        try:
            func(*args, **kwargs)
            total_time = max(1, int((time.time() - start_time) * 1000))
            events.request.fire(
                request_type="grpc",
                name=name,
                response_time=total_time,
                response_length=0,
                exception=None,
            )
        except Exception as e:
            total_time = max(1, int((time.time() - start_time) * 1000))
            events.request.fire(
                request_type="grpc",
                name=name,
                response_time=total_time,
                response_length=0,
                exception=e,
            )
            raise

    @task(6)
    def get_all_terms(self):
        self._send_request_metrics(
            "gRPC Get All Terms",
            self.stub.ListTerms,
            glossary_pb2.Empty()
        )

    @task(3)
    def create_term(self):
        new_term_data = generate_random_term()
        keyword = new_term_data["keyword"]
        description = new_term_data["description"]

        self._send_request_metrics(
            "gRPC Create Term",
            self.stub.CreateTerm,
            glossary_pb2.CreateTermRequest(
                keyword=keyword,
                description=description
            )
        )
        self.terms.append(keyword)

    @task(1)
    def update_term(self):
        if not self.terms:
            return

        term_to_update = random.choice(self.terms)

        self._send_request_metrics(
            "gRPC Update Term",
            self.stub.UpdateTerm,
            glossary_pb2.UpdateTermRequest(
                keyword=term_to_update,
                description=f"Updated description for {term_to_update}",
            )
        )