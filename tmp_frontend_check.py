from backend.app import create_app

app = create_app()
client = app.test_client()
response = client.get('/frontend')
print('STATUS', response.status_code)
print(response.get_data(as_text=True)[:1000])
