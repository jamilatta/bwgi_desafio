import io
import os
from typing import Iterator

def last_lines(path: str, buffer_size: int = io.DEFAULT_BUFFER_SIZE) -> Iterator[str]:
    """
    Itera sobre as linhas de um arquivo em ordem inversa, similar ao comando `tac`.

    Args:
        path: caminho do arquivo.
        buffer_size: tamanho máximo (em bytes) de cada leitura do arquivo.
                     Padrão: io.DEFAULT_BUFFER_SIZE.

    Returns:
        Iterator[str]: linhas em ordem inversa, cada uma terminada por '\n' se assim for no arquivo.
    """
    with open(path, "rb") as f:  # abrir em modo binário para controle de UTF-8
        f.seek(0, os.SEEK_END)
        file_size = f.tell()
        buffer = b""
        position = file_size

        while position > 0:
            read_size = min(buffer_size, position)
            position -= read_size
            f.seek(position)
            chunk = f.read(read_size)

            # prepend (colocar no início) porque estamos indo de trás pra frente
            buffer = chunk + buffer

            try:
                text = buffer.decode("utf-8")
            except UnicodeDecodeError:
                # pode ter cortado caractere UTF-8 no meio → esperar mais bytes
                continue

            # se chegou aqui, buffer é decodificável
            lines = text.splitlines(keepends=True)

            # se não lemos o arquivo inteiro, pode sobrar fragmento parcial no início
            if position > 0 and not buffer.startswith(b"\n") and not buffer.startswith(b"\r"):
                # a primeira linha pode estar incompleta, guardamos ela pra próxima iteração
                buffer = lines[0].encode("utf-8")
                lines = lines[1:]
            else:
                buffer = b""

            # yield em ordem reversa
            for line in reversed(lines):
                yield line

        # se ainda sobrar algo no buffer (última linha sem \n)
        if buffer:
            yield buffer.decode("utf-8")
