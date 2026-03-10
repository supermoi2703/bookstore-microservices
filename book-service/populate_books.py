#!/usr/bin/env python
"""Populate sample books into the Book Service database."""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'book_service.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from books.models import Book, Category

def populate():
    # Create categories
    cat_names = [
        ('Văn học', 'Sách văn học trong và ngoài nước'),
        ('Kinh tế', 'Sách kinh tế, kinh doanh, tài chính'),
        ('Kỹ năng sống', 'Sách phát triển bản thân và kỹ năng sống'),
        ('Khoa học - Kỹ thuật', 'Sách khoa học tự nhiên và công nghệ'),
        ('Thiếu nhi', 'Sách dành cho trẻ em và thiếu nhi'),
    ]
    cats = {}
    for name, desc in cat_names:
        cat, _ = Category.objects.get_or_create(name=name, defaults={'description': desc})
        cats[name] = cat
        print(f'Category: {cat.name}')

    # Sample books
    books_data = [
        {
            'title': 'Đắc Nhân Tâm',
            'author': 'Dale Carnegie',
            'isbn': '9786041014688',
            'description': 'Cuốn sách kinh điển về nghệ thuật giao tiếp và ứng xử.',
            'price': 86000,
            'stock': 150,
            'category': cats['Kỹ năng sống'],
            'published_year': 1936,
            'publisher': 'NXB Tổng hợp TP.HCM',
        },
        {
            'title': 'Nhà Giả Kim',
            'author': 'Paulo Coelho',
            'isbn': '9786044145648',
            'description': 'Câu chuyện về hành trình tìm kiếm kho báu và ý nghĩa cuộc sống.',
            'price': 79000,
            'stock': 120,
            'category': cats['Văn học'],
            'published_year': 1988,
            'publisher': 'NXB Hội Nhà Văn',
        },
        {
            'title': 'Sapiens: Lược Sử Loài Người',
            'author': 'Yuval Noah Harari',
            'isbn': '9786044851310',
            'description': 'Lịch sử của loài người từ thời tiền sử đến hiện đại.',
            'price': 189000,
            'stock': 80,
            'category': cats['Khoa học - Kỹ thuật'],
            'published_year': 2011,
            'publisher': 'NXB Tri Thức',
        },
        {
            'title': 'Tư Duy Nhanh và Chậm',
            'author': 'Daniel Kahneman',
            'isbn': '9786043387810',
            'description': 'Khám phá hai hệ thống tư duy của con người.',
            'price': 154000,
            'stock': 60,
            'category': cats['Kỹ năng sống'],
            'published_year': 2011,
            'publisher': 'NXB Thế Giới',
        },
        {
            'title': 'Bố Già',
            'author': 'Mario Puzo',
            'isbn': '9786041049611',
            'description': 'Tiểu thuyết kinh điển về thế giới mafia nước Mỹ.',
            'price': 125000,
            'stock': 100,
            'category': cats['Văn học'],
            'published_year': 1969,
            'publisher': 'NXB Hội Nhà Văn',
        },
        {
            'title': 'Khởi Nghiệp Tinh Gọn',
            'author': 'Eric Ries',
            'isbn': '9786041144002',
            'description': 'Phương pháp xây dựng doanh nghiệp theo mô hình tinh gọn.',
            'price': 109000,
            'stock': 90,
            'category': cats['Kinh tế'],
            'published_year': 2011,
            'publisher': 'NXB Lao Động',
        },
        {
            'title': 'Người Giàu Có Nhất thành Babylon',
            'author': 'George S. Clason',
            'isbn': '9786041003569',
            'description': 'Các bí quyết làm giàu qua câu chuyện thành Babylon cổ đại.',
            'price': 68000,
            'stock': 200,
            'category': cats['Kinh tế'],
            'published_year': 1926,
            'publisher': 'NXB Tổng hợp TP.HCM',
        },
        {
            'title': 'Doraemon (Tập 1)',
            'author': 'Fujiko F Fujio',
            'isbn': '9784091404015',
            'description': 'Cuộc phiêu lưu của Doraemon và Nobita.',
            'price': 25000,
            'stock': 300,
            'category': cats['Thiếu nhi'],
            'published_year': 1969,
            'publisher': 'NXB Kim Đồng',
        },
        {
            'title': 'Harry Potter và Hòn Đá Phù Thủy',
            'author': 'J.K. Rowling',
            'isbn': '9786041029101',
            'description': 'Tập đầu tiên trong series Harry Potter nổi tiếng.',
            'price': 116000,
            'stock': 180,
            'category': cats['Văn học'],
            'published_year': 1997,
            'publisher': 'NXB Trẻ',
        },
        {
            'title': 'Python cho Người Mới Bắt Đầu',
            'author': 'Al Sweigart',
            'isbn': '9781593279288',
            'description': 'Học lập trình Python từ cơ bản đến nâng cao.',
            'price': 185000,
            'stock': 75,
            'category': cats['Khoa học - Kỹ thuật'],
            'published_year': 2015,
            'publisher': 'NXB Thông Tin và Truyền Thông',
        },
    ]

    for b in books_data:
        book, created = Book.objects.get_or_create(
            isbn=b['isbn'],
            defaults=b
        )
        if created:
            print(f'Created: {book.title}')
        else:
            print(f'Already exists: {book.title}')

    print(f'\nTotal books: {Book.objects.count()}')
    print('Done!')

if __name__ == '__main__':
    populate()
