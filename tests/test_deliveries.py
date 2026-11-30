from uuid import uuid4

def payload():
    return {"collector_id": str(uuid4()), "buy_back_point_id": str(uuid4()),
            "items": [{"material_type": "PET", "weight_kg": 10.0}]}

def test_m1_create_and_list(client):
    response = client.post('/api/v1/deleveries', json=payload())
    assert response.status_code == 201
    assert response.json()['total_amount_xaf'] == 3000
    assert client.get('/api/v1/deleveries').status_code == 200

def test_invalid_weight_rejected(client):
    data = payload(); data['items'][0]['weight_kg'] = 0
    assert client.post('/api/v1/deleveries', json=data).status_code == 422

def test_m2_get_replace_delete(client):
    created = client.post('/api/v1/deleveries', json=payload()).json(); item_id=created['id']
    assert client.get(f'/api/v1/deleveries/{item_id}').status_code == 200
    replacement = payload()
    assert client.put(f'/api/v1/deleveries/{item_id}', json=replacement).status_code == 200
    assert client.delete(f'/api/v1/deleveries/{item_id}').status_code == 204

def test_m3_confirm_updates_stock_and_wallet_once(client):
    data=payload(); collector=data['collector_id']; point=data['buy_back_point_id']
    created=client.post('/api/v1/deleveries', json=data).json(); did=created['id']
    assert client.post(f'/api/v1/deleveries/{did}/confirm').status_code == 200
    assert client.get('/api/v1/stock').json()['stock'][0]['weight_kg'] == 10.0
    assert client.get(f'/api/v1/wallets/{collector}').json()['balance_xaf'] == 3000
    assert client.post(f'/api/v1/deleveries/{did}/confirm').status_code == 422

def test_bale_requires_stock_and_can_be_reserved(client):
    data=payload(); client.post('/api/v1/deleveries', json=data)
    did=client.get('/api/v1/deleveries').json()['deliveries'][0]['id']
    client.post(f'/api/v1/deleveries/{did}/confirm')
    bale=client.post('/api/v1/bales', json={"buy_back_point_id":data['buy_back_point_id'],
        "material_type":"PET", "weight_kg":5, "asking_price_xaf":2000})
    assert bale.status_code == 201
    reserved=client.post(f"/api/v1/bales/{bale.json()['id']}/reserve", params={"recycler_id":str(uuid4())})
    assert reserved.json()['status'] == 'RESERVED'
