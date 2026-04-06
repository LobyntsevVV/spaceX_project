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

Starship_request = {
    'date': date.today(),
    'description': 'до северной станции',
    'result': {
        'count': 2,
        'id': 1
    }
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
    good = next((item for item in Starship_goods if item['id'] == id), None)
    context = {
        'data': {
            'good': good,
            'id': id
        }
    }
    return render(request, 'good.html', context)

def Starship_delivery(request, id):
    orders = Starship_goods[:2]
    context = {
        'orders': orders,
        'date': Starship_request['date'],
        'id': Starship_request['result']['id'],
        'count': Starship_request['result']['count'],
        'description': Starship_request['description'],

    }
    return render(request, 'spacex_delivery_request.html', context)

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