from app.services.repository import Repository


class Response:
    def __init__(self, data):
        self.data = data


class Query:
    def __init__(self, pages, calls):
        self.pages = pages
        self.calls = calls
        self.start = 0
        self.end = 0

    def select(self, *_):
        return self

    def eq(self, *_):
        return self

    def order(self, *_args, **_kwargs):
        return self

    def range(self, start, end):
        self.start = start
        self.end = end
        self.calls.append((start, end))
        return self

    def execute(self):
        if self.start in self.pages:
            rows = self.pages[self.start]
        else:
            rows = self.pages.get(0, [])[self.start:]
        return Response(rows[: self.end - self.start + 1])


class Client:
    def __init__(self, pages):
        self.pages = pages
        self.calls = []

    def table(self, _):
        return Query(self.pages, self.calls)


def test_list_fetches_all_pages_by_default(monkeypatch):
    client = Client({
        0: [{"id": str(i)} for i in range(500)],
        500: [{"id": "500"}],
        1000: [],
    })
    monkeypatch.setattr("app.services.repository.get_supabase_client", lambda: client)

    rows = Repository("inventory_batches").list(page_size=500)

    assert len(rows) == 501
    assert client.calls == [(0, 499), (500, 999)]

