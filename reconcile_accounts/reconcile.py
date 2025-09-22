from datetime import datetime, timedelta
from copy import deepcopy
from typing import List, Tuple


def reconcile_accounts(
    trans1: List[List[str]],
    trans2: List[List[str]]
) -> Tuple[List[List[str]], List[List[str]]]:
    """
    Faz a conciliação entre duas listas de transações financeiras.
    Cada transação deve ter a estrutura:
        [data (YYYY-MM-DD), departamento, valor, beneficiário]

    Retorna duas novas listas, cada uma com uma coluna extra à direita,
    indicando se a transação foi encontrada (FOUND) ou não (MISSING).

    Exemplo da esttrutura de uma transação:
        ["2023-01-15", "Vendas", "1500.00", "Empresa X"]
    """

    # copiando as listas para não modificar as originais
    out1 = deepcopy(trans1)
    out2 = deepcopy(trans2)

    # listas para marcar transações já usadas
    # Exemplo: [False, False, False]
    used2: List[bool] = [False] * len(trans2)

    def parse_date(date_str: str) -> datetime:
        """
        Converte uma string no formato `YYYY-MM-DD` para datetime.
        """
        try:
            return datetime.strptime(date_str, "%Y-%m-%d")
        except (ValueError, TypeError) as e:
            raise ValueError(f"Data inválida: '{date_str}'. Esperado formato YYYY-MM-DD.") from e

    def match(tx1: List[str], tx2: List[str]) -> bool:
        """
        Verifica se duas transações são equivalentes
        (ignorando a data).

        Args:
            tx1 (List[str]): Transação no formato [data, departamento, valor, beneficiário]
            tx2 (List[str]): Outra transação no mesmo formato

        Returns:
            bool: True se as transações forem iguais em
                departamento, valor e beneficiário; False caso contrário.

        Raises:
            ValueError: Se a transação não tiver pelo menos 4 colunas.
            TypeError: Se os elementos não forem strings.
        """
        try:
            if len(tx1) < 4 or len(tx2) < 4:
                raise ValueError("Cada transação deve ter pelo menos 4 colunas: data, departamento, valor, beneficiário.")

            if not all(isinstance(x, str) for x in tx1[:4] + tx2[:4]):
                raise TypeError("Todos os campos das transações devem ser strings.")

            return (
                tx1[1] == tx2[1] and  # departamento
                tx1[2] == tx2[2] and  # valor
                tx1[3] == tx2[3]      # beneficiário
            )
        except Exception as e:
            # Levantar o erro.
            raise

    # Complexidade O(n*m), onde n e m são os tamanhos das listas
    for i, t1 in enumerate(out1):
        d1 = parse_date(t1[0])
        best_idx: int | None = None
        best_date: datetime | None = None

        for j, t2 in enumerate(out2):
            if used2[j]:
                continue
            if not match(t1, t2):
                continue

            d2 = parse_date(t2[0])
            delta = abs(d1 - d2)

            if delta <= timedelta(days=1):
                if best_date is None or d2 < best_date:
                    best_idx = j
                    best_date = d2

        if best_idx is not None:
            out1[i].append("FOUND")
            out2[best_idx].append("FOUND")
            used2[best_idx] = True
        else:
            out1[i].append("MISSING")

    for j, t2 in enumerate(out2):
        if len(t2) == 4:
            t2.append("MISSING")

    return out1, out2
