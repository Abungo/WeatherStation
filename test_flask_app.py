import pytest
import flask_app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_weather.db"
    monkeypatch.setenv("WEATHER_DB_PATH", str(db_file))
    flask_app.init_db()
    flask_app.app.config["TESTING"] = True
    with flask_app.app.test_client() as c:
        yield c


def test_index_serves_dashboard(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Weather at Manipur University" in resp.data


def test_get_data_empty(client):
    resp = client.get("/get_data")
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_api_validation_errors(client):
    assert client.post("/api", data="not json", content_type="text/plain").status_code == 400
    assert client.post("/api", json={"temperature": 25.0}).status_code == 400
    resp = client.post(
        "/api",
        json={"timestamp": "2026-12-22 10:00:00", "temperature": "bad", "humidity": 50, "pressure": 1010},
    )
    assert resp.status_code == 400
    resp_bool = client.post(
        "/api",
        json={"timestamp": "2026-12-22 10:00:00", "temperature": True, "humidity": 50, "pressure": 1010},
    )
    assert resp_bool.status_code == 400


def test_api_store_and_get_data(client):
    for i in range(12):
        resp = client.post(
            "/api",
            json={
                "timestamp": "ignored-by-server",
                "temperature": 20.0 + i,
                "humidity": 60.0 + i,
                "pressure": 1010.0 + i,
            },
        )
        assert resp.status_code == 201

    all_resp = client.get("/get_data")
    assert all_resp.status_code == 200
    all_rows = all_resp.get_json()
    assert len(all_rows) == 12
    assert all_rows[0][1] == 20.0
    assert all_rows[-1][1] == 31.0

    last_10 = client.get("/get_data?ds=2").get_json()
    assert len(last_10) == 10
    assert last_10[0][1] == 22.0
    assert last_10[-1][1] == 31.0

    today_str = all_rows[0][0][:10]
    by_date = client.get(f"/get_data?date={today_str}").get_json()
    assert len(by_date) == 12

    empty_date = client.get("/get_data?date=1999-01-01").get_json()
    assert empty_date == []


def test_realtime_api_flow(client):
    assert client.get("/get_realtime_data").status_code == 404

    resp1 = client.post("/realtime_api", json={"temperature": 24.5, "humidity": 65.0, "pressure": 1012.3})
    assert resp1.status_code == 200

    resp2 = client.post("/realtime_api", json={"temperature": 25.0, "humidity": 64.0, "pressure": 1013.0})
    assert resp2.status_code == 200

    latest = client.get("/get_realtime_data")
    assert latest.status_code == 200
    assert latest.get_json() == [25.0, 64.0, 1013.0]


def test_get_time(client):
    resp = client.get("/get_time")
    assert resp.status_code == 200
    text = resp.get_data(as_text=True)
    assert len(text) == 19
    assert text[4] == "-" and text[10] == " "
