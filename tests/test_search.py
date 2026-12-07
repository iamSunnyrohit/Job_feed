from jobfeed.feed import load, search, fresher_feed, is_fresher
from server import handle


def test_search_default_is_fresher_newest_first():
    out = search(load())
    assert out and all(is_fresher(j) for j in out)
    dates = [j["posted_on"] for j in out]
    assert dates == sorted(dates, reverse=True)


def test_search_city_alias_and_role():
    out = search(load(), city="bangalore", role_contains="ENGINEER")
    assert out and all(j["city"] == "Bengaluru" and "engineer" in j["title"].lower() for j in out)


def test_fresher_only_false_returns_more():
    jobs = load()
    assert len(search(jobs, fresher_only=False)) > len(search(jobs))


def test_no_duplicates_in_feed():
    out = fresher_feed(load())
    keys = [(j["company"].lower(), j["title"].lower(), j["city"].lower()) for j in out]
    assert len(keys) == len(set(keys))


def test_endpoint():
    status, data = handle("/jobs?city=Pune&q=analyst")
    assert status == 200 and all(j["city"] == "Pune" for j in data)
    assert handle("/nope")[0] == 404