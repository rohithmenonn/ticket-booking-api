import threading, requests

def test_concurrent_booking():
    event = requests.post("http://localhost:8000/events", params={"name":"Concert","tickets":1}).json()
    event_id = event["event_id"]

    results = []
    def book():
        r = requests.post("http://localhost:8000/book", params={"event_id":event_id,"user_id":1})
        results.append(r.status_code)

    threads = [threading.Thread(target=book) for _ in range(5)]
    [t.start() for t in threads]
    [t.join() for t in threads]

    assert results.count(200) == 1
