import requests
import random
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from faker import Faker
from books.models import Category, Author, Book

fake = Faker()

OPENLIBRARY_SEARCH = "https://openlibrary.org/search.json?q={}&limit=100"
OPENLIBRARY_COVER = "https://covers.openlibrary.org/b/id/{}-L.jpg"
OPENLIBRARY_AUTHOR = "https://openlibrary.org{}"


class Command(BaseCommand):
    help = "Seed database with real Arabic and English books"

    def handle(self, *args, **kwargs):
        Book.objects.all().delete()
        Author.objects.all().delete()
        Category.objects.all().delete()

        categories = list(Category.objects.all())
        if not categories:
            categories = [
                Category.objects.create(name="Fiction", icon="fa-book"),
                Category.objects.create(name="Science", icon="fa-flask"),
                Category.objects.create(name="History", icon="fa-landmark"),
                Category.objects.create(name="Technology", icon="fa-laptop"),
            ]

        search_terms = ["fiction", "science", "history", "technology", "novel"]
        created_count = 0

        for term in search_terms:
            response = requests.get(OPENLIBRARY_SEARCH.format(term)).json()
            books_data = response.get("docs", [])

            for item in books_data:
                if created_count >= 120:
                    break

                title = item.get("title")
                author_name = item.get("author_name", ["Unknown"])[0]
                cover_id = item.get("cover_i")

                if not title:
                    continue

                # Create or get author
                author, created = Author.objects.get_or_create(
                    name=author_name,
                    defaults={"bio": fake.text(max_nb_chars=200)}
                )

                # Add author photo (random realistic face)
                if not author.photo:
                    try:
                        img_response = requests.get(
                            "https://randomuser.me/api/portraits/men/{}.jpg".format(random.randint(1, 99)))
                        author.photo.save(
                            f"{author.name}.jpg",
                            ContentFile(img_response.content),
                            save=True
                        )
                    except:
                        pass

                # Create book
                book = Book.objects.create(
                    title=title,
                    author=author,
                    category=random.choice(categories),
                    publication_year=random.randint(1950, 2024),
                    pages=random.randint(100, 800),
                    language=random.choice(["English", "Arabic"]),
                    description=fake.text(max_nb_chars=400),
                    total_copies=random.randint(1, 10),
                    available_copies=random.randint(0, 5),
                )

                # Add book cover
                if cover_id:
                    try:
                        cover_response = requests.get(
                            OPENLIBRARY_COVER.format(cover_id))
                        book.cover.save(
                            f"{title}.jpg",
                            ContentFile(cover_response.content),
                            save=True
                        )
                    except:
                        pass

                # Add Author photo from OpenLibrary if available
                author_key = item.get("author_key", [None])[0]
                if author_key:
                    try:
                        author_response = requests.get(
                            OPENLIBRARY_AUTHOR.format(author_key)).json()
                        photos = author_response.get("photos", [])
                        if photos:
                            img_response = requests.get(
                                OPENLIBRARY_COVER.format(photos[0]))
                            author.photo.save(
                                f"{author.name}.jpg",
                                ContentFile(img_response.content),
                                save=True
                            )
                    except:
                        pass

                created_count += 1
                self.stdout.write(f"Created: {title}")

            if created_count >= 120:
                break

        self.stdout.write(self.style.SUCCESS(
            "Successfully created 120 real books with covers!"))
