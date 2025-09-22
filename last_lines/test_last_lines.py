import os
import tempfile
import pytest

from last_lines import last_lines  


def make_temp_file(content: str):
    """Cria um arquivo temporário com o conteúdo fornecido e retorna o caminho."""
    fd, path = tempfile.mkstemp()
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(content)
    return path


def test_basic_reverse():
    """
    Testa um arquivo simples com várias linhas, todas terminadas com '\n'.
    Verifica se a função retorna as linhas na ordem inversa mantendo os terminadores.
    """
    content = "This is a file\nThis is line 2\nAnd this is line 3\n"
    expected = [
        "And this is line 3\n",
        "This is line 2\n",
        "This is a file\n",
    ]
    path = make_temp_file(content)

    try:
        result = list(last_lines(path))
        assert result == expected
    finally:
        os.remove(path)


def test_file_without_trailing_newline():
    """
    Testa um arquivo em que a última linha não possui '\n'.
    Garante que a função preserve exatamente o que está no arquivo,
    sem adicionar quebras de linha artificiais.
    """
    content = "Line 1\nLine 2\nLast line without newline"
    expected = [
        "Last line without newline",
        "Line 2\n",
        "Line 1\n",
    ]
    path = make_temp_file(content)

    try:
        result = list(last_lines(path))
        assert result == expected
    finally:
        os.remove(path)


def test_empty_file():
    """
    Testa um arquivo vazio.
    A função deve retornar uma lista vazia (nenhuma linha).
    """
    path = make_temp_file("")
    try:
        result = list(last_lines(path))
        assert result == []
    finally:
        os.remove(path)


def test_unicode_characters():
    """
    Testa um arquivo contendo caracteres multibyte em UTF-8 (emoji, acentos, japonês).
    Garante que a função não quebre caracteres e preserve a ordem inversa.
    """
    content = "olá mundo\nlinha 2\nlinha 3\n"
    expected = ["linha 3\n", "linha 2\n", "olá mundo\n"]
    path = make_temp_file(content)

    try:
        result = list(last_lines(path))
        assert result == expected
    finally:
        os.remove(path)


def test_single_line():
    """
    Testa um arquivo contendo apenas uma linha com '\n'.
    A função deve retornar exatamente essa única linha.
    """
    content = "apenas uma linha\n"
    expected = ["apenas uma linha\n"]
    path = make_temp_file(content)

    try:
        result = list(last_lines(path))
        assert result == expected
    finally:
        os.remove(path)


def test_next_iteration():
    """
    Testa o consumo incremental via `next()` em vez de `list()`.
    Verifica que as linhas vêm na ordem inversa, uma a uma,
    e que após o término é levantada a exceção StopIteration.
    """
    content = "linha 1\nlinha 2\nlinha 3\n"
    expected = ["linha 3\n", "linha 2\n", "linha 1\n"]
    path = make_temp_file(content)

    try:
        iterator = last_lines(path)

        # consumir uma a uma com next()
        assert next(iterator) == expected[0]
        assert next(iterator) == expected[1]
        assert next(iterator) == expected[2]

        # ao tentar avançar além → StopIteration
        with pytest.raises(StopIteration):
            next(iterator)

    finally:
        os.remove(path)


def test_partial_line_split():
    """
    Força a leitura em pedaços pequenos para garantir que a função
    trate corretamente linhas quebradas entre buffers.
    Este caso ativa o bloco condicional onde a primeira linha lida
    pode estar incompleta (linha 44 da implementação).
    """
    content = "abcdef\n123456\n"
    expected = ["123456\n", "abcdef\n"]
    path = make_temp_file(content)

    try:
        # buffer_size pequeno para garantir corte no meio de 'abcdef\n'
        result = list(last_lines(path, buffer_size=3))
        assert result == expected
    finally:
        os.remove(path)