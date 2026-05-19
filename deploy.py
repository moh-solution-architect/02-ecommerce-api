import boto3, zipfile, io, json, time

AWS = dict(endpoint_url='http://localhost:4566',
           aws_access_key_id='test',
           aws_secret_access_key='test',
           region_name='us-east-1')

lam  = boto3.client('lambda',  **AWS)
apig = boto3.client('apigateway', **AWS)
db   = boto3.resource('dynamodb', **AWS)

print("🚀 نبدأ بناء المتجر...\n")

# ── 1. إنشاء جدول المنتجات في DynamoDB ────────────────────
print("📦 STEP 1: إنشاء جدول المنتجات (products)...")
try:
    table = db.create_table(
        TableName='products',
        KeySchema=[{'AttributeName': 'id', 'KeyType': 'HASH'}],
        AttributeDefinitions=[{'AttributeName': 'id', 'AttributeType': 'S'}],
        BillingMode='PAY_PER_REQUEST'
    )
    table.wait_until_exists()
except: pass

# أضف منتجات حقيقية
products_table = db.Table('products')
products = [
    {'id': 'p001', 'name': 'لابتوب Samsung',  'price': 3500, 'stock': 10},
    {'id': 'p002', 'name': 'آيفون 15',         'price': 4200, 'stock': 5},
    {'id': 'p003', 'name': 'سماعات Sony',      'price': 850,  'stock': 20},
    {'id': 'p004', 'name': 'شاشة LG 27 بوصة', 'price': 1200, 'stock': 8},
]
for p in products:
    products_table.put_item(Item=p)
print(f"   ✅ أضفنا {len(products)} منتجات\n")

# ── 2. إنشاء جدول الطلبات ─────────────────────────────────
print("📦 STEP 2: إنشاء جدول الطلبات (orders)...")
try:
    table = db.create_table(
        TableName='orders',
        KeySchema=[{'AttributeName': 'id', 'KeyType': 'HASH'}],
        AttributeDefinitions=[{'AttributeName': 'id', 'AttributeType': 'S'}],
        BillingMode='PAY_PER_REQUEST'
    )
    table.wait_until_exists()
except: pass
print("   ✅ جدول الطلبات جاهز\n")

# ── 3. رفع Lambda ──────────────────────────────────────────
print("⚡ STEP 3: رفع الموظف الآلي (Lambda)...")
buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w') as z:
    z.write('store.py', 'store.py')
buf.seek(0)
try: lam.delete_function(FunctionName='store-api')
except: pass
resp = lam.create_function(
    FunctionName='store-api',
    Runtime='python3.11',
    Role='arn:aws:iam::000000000000:role/lambda-s3-processor-role',
    Handler='store.handler',
    Code={'ZipFile': buf.read()},
    Timeout=30
)
fn_arn = resp['FunctionArn']
# انتظر يصير Active
for _ in range(20):
    if lam.get_function(FunctionName='store-api')['Configuration']['State'] == 'Active': break
    time.sleep(2)
print(f"   ✅ Lambda شغال\n")

# ── 4. إنشاء API Gateway (الباب الرئيسي) ─────────────────
print("🚪 STEP 4: إنشاء API Gateway (باب المتجر)...")
api  = apig.create_rest_api(name='noon-store')
api_id = api['id']
root_id = apig.get_resources(restApiId=api_id)['items'][0]['id']

def make_endpoint(path, method):
    res = apig.create_resource(restApiId=api_id, parentId=root_id, pathPart=path)
    res_id = res['id']
    apig.put_method(restApiId=api_id, resourceId=res_id,
                    httpMethod=method, authorizationType='NONE')
    apig.put_integration(restApiId=api_id, resourceId=res_id,
                         httpMethod=method, type='AWS_PROXY',
                         integrationHttpMethod='POST', uri=
                         f'arn:aws:apigateway:us-east-1:lambda:path/2015-03-31/functions/{fn_arn}/invocations')
    lam.add_permission(FunctionName='store-api',
                       StatementId=f'apig-{path}-{method}',
                       Action='lambda:InvokeFunction',
                       Principal='apigateway.amazonaws.com')
    return res_id

make_endpoint('products', 'GET')
make_endpoint('order',    'POST')
make_endpoint('orders',   'GET')

apig.create_deployment(restApiId=api_id, stageName='live')
url = f"http://localhost:4566/restapis/{api_id}/live/_user_request_"
print(f"   ✅ API جاهز!\n")

print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
print("🎉 المتجر شغال! الروابط:")
print(f"   👕 المنتجات : {url}/products")
print(f"   🛒 طلب جديد : {url}/order  (POST)")
print(f"   📋 طلباتي   : {url}/orders")
print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

# احفظ الـ URL
with open('/tmp/store_url.txt', 'w') as f: f.write(url)
