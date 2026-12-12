from copy import deepcopy

import pytest
from fastapi.testclient import TestClient
from src.app import app, activities


@pytest.fixture
def client():
    original = deepcopy(activities)
    with TestClient(app) as api:
        yield api
    activities.clear()
    activities.update(original)


def test_home(client):
    result = client.get('/')
    assert result.status_code == 200
    assert result.url.path == '/static/index.html'


def test_catalog(client):
    result = client.get('/activities')
    assert result.status_code == 200
    assert 'Robotics' in result.json()


def test_signup(client):
    data = {'email': 'student@example.org'}
    result = client.post('/activities/Robotics/signup', params=data)
    assert result.status_code == 200
    assert data['email'] in activities['Robotics']['participants']


def test_duplicate(client):
    data = {'email': 'student@example.org'}
    url = '/activities/Robotics/signup'
    client.post(url, params=data)
    result = client.post(url, params=data)
    assert result.status_code == 400
    assert activities['Robotics']['participants'].count(data['email']) == 1


def test_unknown_activity(client):
    result = client.post('/activities/Missing/signup', params={'email': 'a@example.org'})
    assert result.status_code == 404


def test_unregister(client):
    data = {'email': 'student@example.org'}
    client.post('/activities/Robotics/signup', params=data)
    result = client.delete('/activities/Robotics/unregister', params=data)
    assert result.status_code == 200
    assert data['email'] not in activities['Robotics']['participants']


@pytest.mark.parametrize('club', ['Robotics', 'Missing'])
def test_missing_enrollment(client, club):
    data = {'email': 'nobody@example.org'}
    result = client.delete(f'/activities/{club}/unregister', params=data)
    assert result.status_code == 404
