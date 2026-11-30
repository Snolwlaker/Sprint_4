import pytest


class TestBooksCollector:

    @pytest.mark.parametrize(
        'name, expected',
        [
            pytest.param('', {}, id='empty'),
            pytest.param('А', {'А': ''}, id='one-character'),
            pytest.param('А' * 40, {'А' * 40: ''}, id='forty-characters'),
            pytest.param('А' * 41, {}, id='forty-one-characters'),
        ],
    )
    def test_add_new_book_validates_title_length(self, collector, name, expected):
        collector.add_new_book(name)

        assert collector.get_books_genre() == expected

    def test_add_new_book_again_preserves_genre(self, collector):
        collector.add_new_book('Дюна')
        collector.set_book_genre('Дюна', 'Фантастика')

        collector.add_new_book('Дюна')

        assert collector.get_books_genre() == {'Дюна': 'Фантастика'}

    @pytest.mark.parametrize(
        'name, genre, expected',
        [
            pytest.param('Дюна', 'Фантастика', {'Дюна': 'Фантастика'}, id='valid'),
            pytest.param('Дюна', 'Поэзия', {'Дюна': ''}, id='unknown-genre'),
            pytest.param('Солярис', 'Фантастика', {'Дюна': ''}, id='unknown-book'),
        ],
    )
    def test_set_book_genre_requires_known_book_and_genre(self, collector, name, genre, expected):
        collector.add_new_book('Дюна')

        collector.set_book_genre(name, genre)

        assert collector.get_books_genre() == expected

    @pytest.mark.parametrize(
        'name, expected',
        [
            pytest.param('Дюна', 'Фантастика', id='assigned'),
            pytest.param('Солярис', '', id='unassigned'),
            pytest.param('Дракула', None, id='missing-book'),
        ],
    )
    def test_get_book_genre_returns_genre_by_title(self, collector, name, expected):
        collector.add_new_book('Дюна')
        collector.set_book_genre('Дюна', 'Фантастика')
        collector.add_new_book('Солярис')

        assert collector.get_book_genre(name) == expected

    @pytest.mark.parametrize(
        'genre, expected',
        [
            pytest.param('Фантастика', ['Дюна', 'Солярис'], id='matching-books'),
            pytest.param('Комедии', [], id='no-matching-books'),
            pytest.param('Поэзия', [], id='unknown-genre'),
        ],
    )
    def test_get_books_with_specific_genre_filters_catalog(self, collector, genre, expected):
        for name, book_genre in [
            ('Дюна', 'Фантастика'),
            ('Солярис', 'Фантастика'),
            ('Дракула', 'Ужасы'),
        ]:
            collector.add_new_book(name)
            collector.set_book_genre(name, book_genre)

        assert collector.get_books_with_specific_genre(genre) == expected

    def test_get_books_genre_returns_entire_catalog(self, collector):
        collector.add_new_book('Дюна')
        collector.set_book_genre('Дюна', 'Фантастика')
        collector.add_new_book('Солярис')

        assert collector.get_books_genre() == {'Дюна': 'Фантастика', 'Солярис': ''}

    def test_get_books_for_children_excludes_age_rated_and_unassigned_books(self, collector):
        for name, genre in [
            ('Дюна', 'Фантастика'),
            ('Шрек', 'Мультфильмы'),
            ('Дракула', 'Ужасы'),
            ('Шерлок Холмс', 'Детективы'),
        ]:
            collector.add_new_book(name)
            collector.set_book_genre(name, genre)
        collector.add_new_book('Солярис')

        assert collector.get_books_for_children() == ['Дюна', 'Шрек']

    @pytest.mark.parametrize(
        'name, expected',
        [
            pytest.param('Дюна', ['Дюна'], id='catalog-book'),
            pytest.param('Солярис', [], id='unknown-book'),
        ],
    )
    def test_add_book_in_favorites_adds_only_known_books_once(self, collector, name, expected):
        collector.add_new_book('Дюна')

        collector.add_book_in_favorites(name)
        collector.add_book_in_favorites(name)

        assert collector.get_list_of_favorites_books() == expected

    @pytest.mark.parametrize(
        'name, expected',
        [
            pytest.param('Дюна', ['Солярис'], id='favorite-book'),
            pytest.param('Дракула', ['Дюна', 'Солярис'], id='absent-from-favorites'),
        ],
    )
    def test_delete_book_from_favorites_only_removes_requested_book(self, collector, name, expected):
        for favorite in ('Дюна', 'Солярис'):
            collector.add_new_book(favorite)
            collector.add_book_in_favorites(favorite)
        collector.add_new_book('Дракула')

        collector.delete_book_from_favorites(name)

        assert collector.get_list_of_favorites_books() == expected

    def test_get_list_of_favorites_books_empty_by_default(self, collector):
        assert collector.get_list_of_favorites_books() == []

    def test_get_list_of_favorites_books_returns_added_books(self, collector):
        for name in ('Дюна', 'Солярис'):
            collector.add_new_book(name)
            collector.add_book_in_favorites(name)

        assert collector.get_list_of_favorites_books() == ['Дюна', 'Солярис']
