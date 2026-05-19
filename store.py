"""
المتجر الإلكتروني — Lambda Function
يستقبل طلبات من API Gateway ويتعامل مع DynamoDB
"""
import json, boto3, uuid
from datetime import datetime

# الاتصال بـ DynamoDB (قاعدة البيانات)
db = boto3.resource('dynamodb',
    endpoint_url='http://host.docker.internal:4566',
    aws_access_key_id='test',
    aws_secret_access_key='test',
    region_name='us-east-1'
)

def handler(event, context):
    method = event.get('httpMethod', 'GET')
    path   = event.get('path', '/')

    # ── GET /products — اعرض كل المنتجات ──────────────────
    if method == 'GET' and path == '/products':
        table    = db.Table('products')
        result   = table.scan()
        return ok(result['Items'])

    # ── POST /order — اطلب منتج ────────────────────────────
    elif method == 'POST' and path == '/order':
        body       = json.loads(event.get('body', '{}'))
        product_id = body.get('product_id')
        username   = body.get('username')

        # تحقق إن المنتج موجود
        products = db.Table('products')
        item     = products.get_item(Key={'id': product_id}).get('Item')
        if not item:
            return error('المنتج مو موجود!')

        # احفظ الطلب
        orders    = db.Table('orders')
        order_id  = str(uuid.uuid4())[:8]
        order     = {
            'id':         order_id,
            'username':   username,
            'product':    item['name'],
            'price':      item['price'],
            'status':     '⏳ قيد المعالجة',
            'ordered_at': datetime.utcnow().isoformat()
        }
        orders.put_item(Item=order)
        return ok({'message': f"✅ تم طلبك رقم #{order_id}!", 'order': order})

    # ── GET /orders — شوف كل الطلبات ──────────────────────
    elif method == 'GET' and path == '/orders':
        table  = db.Table('orders')
        result = table.scan()
        return ok(result['Items'])

    return error('الصفحة مو موجودة')

def ok(data):
    return {'statusCode': 200,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps(data, ensure_ascii=False, default=str)}

def error(msg):
    return {'statusCode': 400,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': msg}, ensure_ascii=False)}
