CUSTOMER_SCHEMA = {
    "type": "object",
    "required": ["id", "firstName", "lastName", "address", "phoneNumber", "ssn"],
    "additionalProperties": False,
    "properties": {
        "id": {"type": "integer"}, 
        "firstName": {"type": "string"},
        "lastName": {"type": "string"},
        "phoneNumber": {"type": "string"},
            "address": {
    "type": "object",
    "required": ["street", "city", "state", "zipCode"],
    "additionalProperties": False,
    "properties": {
        "street": {"type": "string"},
        "city": {"type": "string"},
        "state": {"type": "string"},
        "zipCode": {"type": "string"}
    },
},
        "ssn": {"type": "string"}
    },
}

ACCOUNT_SCHEMA = {
    "type": "object",
    "required": ["id", "customerId", "type", "balance"],
    "additionalProperties": False,
    "properties": {
            "id": {"type": "integer"}, 
            "customerId": {"type": "integer"},
            "type": {"type": "string", "enum": ["CHECKING","LOAN","SAVINGS"]},
            "balance": {"type": "number"},
    }
}

CUSTOMER_ACCOUNT_SCHEMA = {
    "type": "array",
    "items": ACCOUNT_SCHEMA,
    "minItems": 1 
}

TRANSACTION_SCHEMA = {
    "type": "object",
    "required": ["id", "accountId", "type", "date", "amount", "description"],
    "additionalProperties": False,
    "properties": {
            "id": {"type": "integer"}, 
            "accountId": {"type": "integer"},
            "type": {"type": "string", "enum": ["Credit","Debit"]},
            "date": {"type": "integer"},
            "amount": {"type": "number"},
            "description": {"type": "string"}
    }    
}

TRANSACTIONS_SCHEMA = {
    "type": "array",
    "items": TRANSACTION_SCHEMA
}

BILL_PAY_RESULT = {
    "type": "object",
    "required": ["payeeName", "amount", "accountId"],
    "additionalProperties": False,
    "properties": {
            "payeeName": {"type": "string"}, 
            "amount": {"type": "number"},
            "accountId": {"type": "integer"}
    }
    }

LOAN_RESPONSE_SCHEMA = {
    "type": "object",
    "required": ["responseDate","loanProviderName","approved", "accountId"],
    "if":   {"properties": {"approved": {"const": True}}},
    "then": {
        "properties": {"accountId": {"type": "integer"}},
        "not": {"required": ["message"]}
        },
    "else": {
        "properties": {"accountId": {"type": "null"}},
        "required": ["message"]},
    "additionalProperties": False,
    "properties": {
        "responseDate": {"type": "integer"}, 
        "loanProviderName": {"type": "string"},
        "message": {"type": "string"},
        "approved": {"type": "boolean"},
        "accountId": {"type": ["integer", "null"]}
        }    
    }
