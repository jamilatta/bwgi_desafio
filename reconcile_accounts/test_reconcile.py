import pytest
from datetime import datetime, timedelta
from reconcile import reconcile_accounts  # ajuste o import conforme o nome do seu módulo


def test_basic_found_and_missing():
    """
    Verifica o caso básico:
    - Transações idênticas em ambas as listas devem ser marcadas como FOUND.
    - Transações diferentes (mesmo beneficiário, mas valores distintos) devem ser marcadas como MISSING.
    """
    trans1 = [
        ["2020-12-04", "Tecnologia", "16.00", "Bitbucket"],
        ["2020-12-05", "Tecnologia", "50.00", "AWS"],
    ]
    trans2 = [
        ["2020-12-04", "Tecnologia", "16.00", "Bitbucket"],
        ["2020-12-05", "Tecnologia", "49.99", "AWS"],
    ]

    out1, out2 = reconcile_accounts(trans1, trans2)

    assert out1[0][-1] == "FOUND"
    assert out1[1][-1] == "MISSING"
    assert out2[0][-1] == "FOUND"
    assert out2[1][-1] == "MISSING"

def test_large_dataset():
    """
    Testa a conciliação com listas maiores de transações (100 itens cada).
    - Metade deve casar exatamente.
    - A outra metade deve ser marcada como MISSING.
    """

    base_date = datetime(2021, 1, 1)

    # 50 transações idênticas
    trans1 = [[(base_date + timedelta(days=i)).strftime("%Y-%m-%d"), "TI", "100.00", "ServiceX"] for i in range(50)]
    trans2 = [[(base_date + timedelta(days=i)).strftime("%Y-%m-%d"), "TI", "100.00", "ServiceX"] for i in range(50)]

    # 50 extras sem correspondência
    trans1.extend([[(base_date + timedelta(days=50+i)).strftime("%Y-%m-%d"), "Financeiro", "200.00", "BancoY"] for i in range(50)])
    trans2.extend([[(base_date + timedelta(days=50+i)).strftime("%Y-%m-%d"), "RH", "300.00", "FolhaZ"] for i in range(50)])

    out1, out2 = reconcile_accounts(trans1, trans2)

    # Primeiras 50 devem ser FOUND em ambas
    for i in range(50):
        assert out1[i][-1] == "FOUND"
        assert out2[i][-1] == "FOUND"

    # Últimas 50 de cada lista devem ser MISSING
    for i in range(50, 100):
        assert out1[i][-1] == "MISSING"
        assert out2[i][-1] == "MISSING"


def test_date_plus_minus_one_day():
    """
    Testa a regra de tolerância de ±1 dia:
    - Uma transação em 2020-12-05 deve casar com outra em 2020-12-04 (mesmos demais campos).
    """
    trans1 = [
        ["2020-12-05", "Financeiro", "100.00", "BancoX"],
    ]
    trans2 = [
        ["2020-12-04", "Financeiro", "100.00", "BancoX"],  # -1 dia
    ]

    out1, out2 = reconcile_accounts(trans1, trans2)

    assert out1[0][-1] == "FOUND"
    assert out2[0][-1] == "FOUND"


def test_multiple_candidates_prioritize_earliest():
    """
    Testa a regra de prioridade quando há várias opções de correspondência:
    - Se existem transações no dia anterior, mesmo dia e dia seguinte, 
      a escolha deve ser sempre pela data mais antiga.
    """
    trans1 = [
        ["2020-12-25", "TI", "200.00", "GitHub"],
    ]
    trans2 = [
        ["2020-12-24", "TI", "200.00", "GitHub"],  # deve ser escolhido
        ["2020-12-25", "TI", "200.00", "GitHub"],
        ["2020-12-26", "TI", "200.00", "GitHub"],
    ]

    out1, out2 = reconcile_accounts(trans1, trans2)

    assert out1[0][-1] == "FOUND"
    assert out2[0][-1] == "FOUND"  # 24/12 foi escolhido
    assert out2[1][-1] == "MISSING"
    assert out2[2][-1] == "MISSING"


def test_invalid_date_raises():
    """
    Garante que datas inválidas (ex: mês 13) disparem ValueError
    com mensagem adequada.
    """
    trans1 = [["2020-13-01", "RH", "300.00", "Folha"]]  # mês inválido
    trans2 = [["2020-12-01", "RH", "300.00", "Folha"]]

    with pytest.raises(ValueError, match="Data inválida"):
        reconcile_accounts(trans1, trans2)


def test_invalid_transaction_format_raises():
    """
    Garante que transações com formato inválido (menos de 4 colunas) 
    disparem ValueError.
    """
    trans1 = [["2020-12-01", "RH"]]  # faltam colunas
    trans2 = [["2020-12-01", "RH", "300.00", "Folha"]]

    with pytest.raises(ValueError, match="pelo menos 4 colunas"):
        reconcile_accounts(trans1, trans2)


def test_duplicates():
    """
    Testa a conciliação com transações duplicadas:
    - Cada transação de uma lista só pode casar com uma transação da outra.
    - Como ambas em list_a encontram correspondência válida (mesma chave, diferença de 1 dia),
      todas são marcadas como FOUND.
    """
    list_a = [
        ['2020-12-01', 'Dep', '10.00', 'Ben'],
        ['2020-12-02', 'Dep', '10.00', 'Ben']
    ]
    list_b = [
        ['2020-12-01', 'Dep', '10.00', 'Ben'],
        ['2020-12-01', 'Dep', '10.00', 'Ben']
    ]

    out_a, out_b = reconcile_accounts(list_a, list_b)

    # Ambas as de 'a' encontram correspondência em 'b' (por causa do ±1 dia).
    assert out_a[0][4] == 'FOUND'
    assert out_a[1][4] == 'FOUND'
    assert out_b[0][4] == 'FOUND'
    assert out_b[1][4] == 'FOUND'
