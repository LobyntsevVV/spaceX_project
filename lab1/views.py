from django.shortcuts import render
from datetime import date

Starship_goods = [
    {
        'title': 'Жилой модуль',
        'id': 1,
        'file_url': 'http://localhost:9000/lab1/module.PNG',
        'weight': '1000',
        'volume': '250'
    },
    {
        'title': 'Провизия',
        'id': 2,
        'file_url': 'http://localhost:9000/lab1/provision.PNG',
        'weight': '1',
        'volume': '15'
    },
    {
        'title': 'Техника',
        'id': 3,
        'file_url': 'http://localhost:9000/lab1/tech.PNG',
        'weight': '100',
        'volume': '50'
    },
    {
        'title': 'Прекурсоры',
        'id': 4,
        'file_url': 'http://localhost:9000/lab1/precurs.PNG',
        'weight': '15',
        'volume': '7'
    },
    {
        'title': 'Инструменты',
        'id': 5,
        'file_url': 'http://localhost:9000/lab1/tools.PNG',
        'weight': '10',
        'volume': '5'
    },
]

TRASHBOX_DATA = {
    'count': '2',
    'file_url': 'http://localhost:9000/lab1/trashbox.png'
}

SEARCH_DATA = {
    'file_url': 'http://localhost:9000/lab1/search.png'
}

def GetOrders(request):
    return render(request, 'orders.html', {
        'data': {
            'orders': Starship_goods,
            'trashbox': TRASHBOX_DATA,
            'search': SEARCH_DATA,
        }
    })

def GetOrder(request, id):
    order = next((item for item in Starship_goods if item['id'] == id), None)
    context = {
        'data': {
            'order': order,
            'id': id
        }
    }
    return render(request, 'order.html', context)

def spacex_request(request):
    orders = Starship_goods[:2]
    return render(request, 'spacex_delivery_request.html', {'orders': orders})

def sendText(request):
    if request.method == 'POST':
        # Получаем текст из формы
        search_text = request.POST.get('text', '').strip()

        # Фильтруем заказы по вхождению подстроки в название (без учёта регистра)
        if search_text:
            filtered_orders = [
                order for order in Starship_goods
                if search_text.lower() in order['title'].lower()
            ]
        else:
            filtered_orders = Starship_goods  # пустой запрос → все заказы

        # Формируем контекст для шаблона
        context = {
            'data': {
                'orders': filtered_orders,
                'trashbox': TRASHBOX_DATA,
                'search': SEARCH_DATA,
            }
        }
        return render(request, 'orders.html', context)
    else:
        # Если GET-запрос (например, прямой переход по URL) – показываем все заказы
        return GetOrders(request)