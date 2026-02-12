import re
from django.core.exceptions import ValidationError

def validate_cyrillic(value):
    """Валидация только кириллица, пробелы и дефисы"""
    if not re.match(r'^[А-Яа-яЁё\s\-]+$', value):
        raise ValidationError('Поле должно содержать только кириллицу')

def validate_password_strength(value):
    """Валидация пароля: минимум 8 символов, цифры, спецсимволы"""
    if len(value) < 8:
        raise ValidationError('Пароль должен содержать минимум 8 символов')
    if not re.search(r'[0-9]', value):
        raise ValidationError('Пароль должен содержать хотя бы одну цифру')
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', value):
        raise ValidationError('Пароль должен содержать хотя бы один спецсимвол')

def validate_table_number(value):
    """Валидация номера столика"""
    if value < 1 or value > 50:
        raise ValidationError('Номер столика должен быть от 1 до 50')

def validate_persons_count(value):
    """Валидация количества персон"""
    if value < 1 or value > 12:
        raise ValidationError('Количество персон должно быть от 1 до 12')