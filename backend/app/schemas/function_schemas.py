''''
{
    'properties': 
        {'keywords': 
            {
                'title': 'Keywords', 
                'type': 'string'
            }, 
        'city': {
            'default': '', 
            'title': 'City', 
            'type': 'string'}, 
        'citylimit': {
            'default': 'false', 
            'title': 'Citylimit', 
            'type': 'string'}
        }, 
    'required': ['keywords'], 
    'title': 'maps_text_searchArguments', 
    'type': 'object'
}

{
    'properties': {
        'address': {
            'title': 'Address', 
            'type': 'string'
            }, 
        'city': {
            'anyOf': [
                {'type': 'string'}, 
                {'type': 'null'}], 
            'default': None, 
            'title': 'City'
            }
        }, 
    'required': ['address'], 
    'title': 'maps_geoArguments', 
    'type': 'object'
}
'''

