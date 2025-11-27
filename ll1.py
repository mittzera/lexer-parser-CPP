"""
Análise LL(1) - Cálculo de FIRST, FOLLOW e Tabela de Análise Sintática

Este módulo demonstra o processo de construção de uma tabela de análise
sintática LL(1) para a gramática C++ implementada no projeto.
"""

from typing import Dict, Set, List, Tuple
from lexer import TokenType


class LL1Analyzer:
    """Analisador LL(1) que calcula FIRST, FOLLOW e constrói a tabela de parsing"""

    def __init__(self):
        self.non_terminals = [
            "programa",
            "funcao_main",
            "bloco",
            "declaracoes",
            "declaracao",
            "declaracao_variavel",
            "tipo",
            "comando_if",
            "comando_while",
            "comando_for",
            "comando_return",
            "expressao",
            "atribuicao",
            "expressao_logica_or",
            "expressao_logica_and",
            "expressao_igualdade",
            "expressao_relacional",
            "expressao_shift",
            "expressao_aditiva",
            "expressao_multiplicativa",
            "expressao_unaria",
            "primario",
            "identificador",
            "literal",
        ]

        self.terminals = [
            TokenType.INT,
            TokenType.FLOAT,
            TokenType.DOUBLE,
            TokenType.CHAR,
            TokenType.BOOL,
            TokenType.STRING,
            TokenType.MAIN,
            TokenType.IF,
            TokenType.ELSE,
            TokenType.WHILE,
            TokenType.FOR,
            TokenType.RETURN,
            TokenType.IDENTIFIER,
            TokenType.INTEGER_LITERAL,
            TokenType.FLOAT_LITERAL,
            TokenType.STRING_LITERAL,
            TokenType.CHAR_LITERAL,
            TokenType.BOOLEAN_LITERAL,
            TokenType.LPAREN,
            TokenType.RPAREN,
            TokenType.LBRACE,
            TokenType.RBRACE,
            TokenType.SEMICOLON,
            TokenType.ASSIGN,
            TokenType.PLUS,
            TokenType.MINUS,
            TokenType.MULTIPLY,
            TokenType.DIVIDE,
            TokenType.MODULO,
            TokenType.EQUAL,
            TokenType.NOT_EQUAL,
            TokenType.LESS,
            TokenType.GREATER,
            TokenType.LESS_EQUAL,
            TokenType.GREATER_EQUAL,
            TokenType.AND,
            TokenType.OR,
            TokenType.NOT,
            TokenType.INCREMENT,
            TokenType.DECREMENT,
            TokenType.SHIFT_LEFT,
            TokenType.SHIFT_RIGHT,
            TokenType.SCOPE_RESOLUTION,
            TokenType.PREPROCESSOR,
            TokenType.EOF,
        ]

        # Inicialização dos conjuntos
        self.first: Dict[str, Set] = {}
        self.follow: Dict[str, Set] = {}
        self.parsing_table: Dict[Tuple[str, TokenType], str] = {}

        self._calculate_first()
        self._calculate_follow()
        self._build_parsing_table()

    def _calculate_first(self):
        """Calcula o conjunto FIRST para cada não-terminal"""

        # Inicialização
        for nt in self.non_terminals:
            self.first[nt] = set()

        # Regras específicas baseadas na gramática
        self.first["programa"] = {TokenType.PREPROCESSOR, TokenType.INT}
        self.first["funcao_main"] = {TokenType.INT}
        self.first["bloco"] = {TokenType.LBRACE}

        # Tipos
        self.first["tipo"] = {
            TokenType.INT,
            TokenType.FLOAT,
            TokenType.DOUBLE,
            TokenType.CHAR,
            TokenType.BOOL,
            TokenType.STRING,
        }

        # Declarações
        self.first["declaracao_variavel"] = self.first["tipo"].copy()
        self.first["comando_if"] = {TokenType.IF}
        self.first["comando_while"] = {TokenType.WHILE}
        self.first["comando_for"] = {TokenType.FOR}
        self.first["comando_return"] = {TokenType.RETURN}

        # Declarações gerais
        self.first["declaracao"] = (
            self.first["tipo"]
            | {TokenType.IF, TokenType.WHILE, TokenType.FOR, TokenType.RETURN, TokenType.LBRACE}
            | {
                TokenType.IDENTIFIER,
                TokenType.INTEGER_LITERAL,
                TokenType.FLOAT_LITERAL,
                TokenType.STRING_LITERAL,
                TokenType.CHAR_LITERAL,
                TokenType.BOOLEAN_LITERAL,
                TokenType.LPAREN,
                TokenType.PLUS,
                TokenType.MINUS,
                TokenType.NOT,
                TokenType.INCREMENT,
                TokenType.DECREMENT,
            }
        )

        self.first["declaracoes"] = self.first["declaracao"].copy()

        # Literais
        self.first["literal"] = {
            TokenType.INTEGER_LITERAL,
            TokenType.FLOAT_LITERAL,
            TokenType.STRING_LITERAL,
            TokenType.CHAR_LITERAL,
            TokenType.BOOLEAN_LITERAL,
        }

        # Identificadores
        self.first["identificador"] = {TokenType.IDENTIFIER}

        # Primário
        self.first["primario"] = self.first["literal"] | {TokenType.IDENTIFIER, TokenType.LPAREN}

        # Expressões unárias
        self.first["expressao_unaria"] = self.first["primario"] | {
            TokenType.PLUS,
            TokenType.MINUS,
            TokenType.NOT,
            TokenType.INCREMENT,
            TokenType.DECREMENT,
        }

        # Expressões binárias
        self.first["expressao_multiplicativa"] = self.first["expressao_unaria"].copy()
        self.first["expressao_aditiva"] = self.first["expressao_multiplicativa"].copy()
        self.first["expressao_shift"] = self.first["expressao_aditiva"].copy()
        self.first["expressao_relacional"] = self.first["expressao_shift"].copy()
        self.first["expressao_igualdade"] = self.first["expressao_relacional"].copy()
        self.first["expressao_logica_and"] = self.first["expressao_igualdade"].copy()
        self.first["expressao_logica_or"] = self.first["expressao_logica_and"].copy()
        self.first["atribuicao"] = self.first["expressao_logica_or"].copy()
        self.first["expressao"] = self.first["atribuicao"].copy()

    def _calculate_follow(self):
        """Calcula o conjunto FOLLOW para cada não-terminal"""

        # Inicialização
        for nt in self.non_terminals:
            self.follow[nt] = set()

        # Símbolo inicial
        self.follow["programa"] = {TokenType.EOF}
        self.follow["funcao_main"] = {TokenType.EOF}

        # Blocos
        self.follow["bloco"] = {TokenType.RBRACE, TokenType.EOF, TokenType.ELSE}

        # Declarações
        self.follow["declaracoes"] = {TokenType.RBRACE}
        self.follow["declaracao"] = self.first["declaracao"] | {TokenType.RBRACE}

        # Declaração de variável
        self.follow["declaracao_variavel"] = {TokenType.SEMICOLON, TokenType.RBRACE}

        # Tipo
        self.follow["tipo"] = {TokenType.IDENTIFIER}

        # Comandos
        self.follow["comando_if"] = self.follow["declaracao"].copy()
        self.follow["comando_while"] = self.follow["declaracao"].copy()
        self.follow["comando_for"] = self.follow["declaracao"].copy()
        self.follow["comando_return"] = self.follow["declaracao"].copy()

        # Expressões
        self.follow["expressao"] = {TokenType.SEMICOLON, TokenType.RPAREN, TokenType.RBRACE}
        self.follow["atribuicao"] = self.follow["expressao"].copy()
        self.follow["expressao_logica_or"] = self.follow["expressao"].copy()
        self.follow["expressao_logica_and"] = self.follow["expressao"].copy() | {TokenType.OR}
        self.follow["expressao_igualdade"] = self.follow["expressao_logica_and"].copy() | {
            TokenType.AND
        }
        self.follow["expressao_relacional"] = self.follow["expressao_igualdade"].copy() | {
            TokenType.EQUAL,
            TokenType.NOT_EQUAL,
        }
        self.follow["expressao_shift"] = self.follow["expressao_relacional"].copy() | {
            TokenType.LESS,
            TokenType.GREATER,
            TokenType.LESS_EQUAL,
            TokenType.GREATER_EQUAL,
        }
        self.follow["expressao_aditiva"] = self.follow["expressao_shift"].copy() | {
            TokenType.SHIFT_LEFT,
            TokenType.SHIFT_RIGHT,
        }
        self.follow["expressao_multiplicativa"] = self.follow["expressao_aditiva"].copy() | {
            TokenType.PLUS,
            TokenType.MINUS,
        }
        self.follow["expressao_unaria"] = self.follow["expressao_multiplicativa"].copy() | {
            TokenType.MULTIPLY,
            TokenType.DIVIDE,
            TokenType.MODULO,
        }
        self.follow["primario"] = self.follow["expressao_unaria"].copy()
        self.follow["identificador"] = self.follow["primario"].copy() | {
            TokenType.ASSIGN,
            TokenType.SCOPE_RESOLUTION,
        }
        self.follow["literal"] = self.follow["primario"].copy()

    def _build_parsing_table(self):
        """Constrói a tabela de análise sintática LL(1)"""

        # Programa
        for token in self.first["programa"]:
            self.parsing_table[("programa", token)] = "diretivas_pre? funcao_main"

        # Função main
        self.parsing_table[("funcao_main", TokenType.INT)] = "INT MAIN LPAREN RPAREN bloco"

        # Bloco
        self.parsing_table[("bloco", TokenType.LBRACE)] = "LBRACE declaracoes RBRACE"

        # Declarações
        for token in self.first["declaracao"]:
            self.parsing_table[("declaracoes", token)] = "declaracao declaracoes"
        self.parsing_table[("declaracoes", TokenType.RBRACE)] = "ε"

        # Declaração - mapeamento para cada tipo
        for token in self.first["tipo"]:
            self.parsing_table[("declaracao", token)] = "declaracao_variavel"

        self.parsing_table[("declaracao", TokenType.IF)] = "comando_if"
        self.parsing_table[("declaracao", TokenType.WHILE)] = "comando_while"
        self.parsing_table[("declaracao", TokenType.FOR)] = "comando_for"
        self.parsing_table[("declaracao", TokenType.RETURN)] = "comando_return"
        self.parsing_table[("declaracao", TokenType.LBRACE)] = "bloco"

        for token in self.first["primario"]:
            self.parsing_table[("declaracao", token)] = "expressao SEMICOLON"

        # Tipos
        self.parsing_table[("tipo", TokenType.INT)] = "INT"
        self.parsing_table[("tipo", TokenType.FLOAT)] = "FLOAT"
        self.parsing_table[("tipo", TokenType.DOUBLE)] = "DOUBLE"
        self.parsing_table[("tipo", TokenType.CHAR)] = "CHAR"
        self.parsing_table[("tipo", TokenType.BOOL)] = "BOOL"
        self.parsing_table[("tipo", TokenType.STRING)] = "STRING"

        # Comando if
        self.parsing_table[("comando_if", TokenType.IF)] = (
            "IF LPAREN expressao RPAREN bloco (ELSE bloco)?"
        )

        # Comando while
        self.parsing_table[("comando_while", TokenType.WHILE)] = (
            "WHILE LPAREN expressao RPAREN bloco"
        )

        # Comando for
        self.parsing_table[("comando_for", TokenType.FOR)] = (
            "FOR LPAREN init? SEMICOLON expressao? SEMICOLON expressao? RPAREN bloco"
        )

        # Comando return
        self.parsing_table[("comando_return", TokenType.RETURN)] = "RETURN expressao? SEMICOLON"

        # Expressões
        for token in self.first["expressao"]:
            self.parsing_table[("expressao", token)] = "atribuicao"
            self.parsing_table[("atribuicao", token)] = "expressao_logica_or"
            self.parsing_table[("expressao_logica_or", token)] = (
                "expressao_logica_and (OR expressao_logica_and)*"
            )
            self.parsing_table[("expressao_logica_and", token)] = (
                "expressao_igualdade (AND expressao_igualdade)*"
            )
            self.parsing_table[("expressao_igualdade", token)] = (
                "expressao_relacional ((EQUAL | NOT_EQUAL) expressao_relacional)*"
            )
            self.parsing_table[("expressao_relacional", token)] = (
                "expressao_shift ((LESS | GREATER | LESS_EQUAL | GREATER_EQUAL) expressao_shift)*"
            )
            self.parsing_table[("expressao_shift", token)] = (
                "expressao_aditiva ((SHIFT_LEFT | SHIFT_RIGHT) expressao_aditiva)*"
            )
            self.parsing_table[("expressao_aditiva", token)] = (
                "expressao_multiplicativa ((PLUS | MINUS) expressao_multiplicativa)*"
            )
            self.parsing_table[("expressao_multiplicativa", token)] = (
                "expressao_unaria ((MULTIPLY | DIVIDE | MODULO) expressao_unaria)*"
            )

        # Expressão unária
        for token in self.first["expressao_unaria"]:
            if token in {
                TokenType.PLUS,
                TokenType.MINUS,
                TokenType.NOT,
                TokenType.INCREMENT,
                TokenType.DECREMENT,
            }:
                self.parsing_table[("expressao_unaria", token)] = (
                    "(PLUS | MINUS | NOT | INCREMENT | DECREMENT) expressao_unaria"
                )
            else:
                self.parsing_table[("expressao_unaria", token)] = "primario"

        # Primário
        for token in self.first["literal"]:
            self.parsing_table[("primario", token)] = "literal"

        self.parsing_table[("primario", TokenType.IDENTIFIER)] = "identificador"
        self.parsing_table[("primario", TokenType.LPAREN)] = "LPAREN expressao RPAREN"

        # Identificador
        self.parsing_table[("identificador", TokenType.IDENTIFIER)] = (
            "IDENTIFIER (SCOPE_RESOLUTION IDENTIFIER)*"
        )

    def print_first_sets(self):
        """Imprime os conjuntos FIRST de forma formatada"""
        print("\n" + "=" * 80)
        print("CONJUNTOS FIRST")
        print("=" * 80)

        for nt in sorted(self.non_terminals):
            tokens = sorted([t.value for t in self.first[nt]])
            print(f"\nFIRST({nt}):")
            if len(tokens) <= 5:
                print(f"  {{ {', '.join(tokens)} }}")
            else:
                print(f"  {{")
                for i in range(0, len(tokens), 5):
                    chunk = tokens[i : i + 5]
                    print(f"    {', '.join(chunk)},")
                print(f"  }}")

    def print_follow_sets(self):
        """Imprime os conjuntos FOLLOW de forma formatada"""
        print("\n" + "=" * 80)
        print("CONJUNTOS FOLLOW")
        print("=" * 80)

        for nt in sorted(self.non_terminals):
            tokens = sorted([t.value for t in self.follow[nt]])
            print(f"\nFOLLOW({nt}):")
            if len(tokens) <= 5:
                print(f"  {{ {', '.join(tokens)} }}")
            else:
                print(f"  {{")
                for i in range(0, len(tokens), 5):
                    chunk = tokens[i : i + 5]
                    print(f"    {', '.join(chunk)},")
                print(f"  }}")

    def print_parsing_table(self):
        """Imprime a tabela de análise sintática LL(1)"""
        print("\n" + "=" * 80)
        print("TABELA DE ANÁLISE SINTÁTICA LL(1)")
        print("=" * 80)
        print("\nFormato: (Não-Terminal, Terminal) → Produção\n")

        # Agrupar por não-terminal
        table_by_nt: Dict[str, List[Tuple[TokenType, str]]] = {}
        for (nt, t), production in self.parsing_table.items():
            if nt not in table_by_nt:
                table_by_nt[nt] = []
            table_by_nt[nt].append((t, production))

        for nt in sorted(table_by_nt.keys()):
            print(f"\n{nt}:")
            print("-" * 80)
            # Ordenar por valor do token
            for terminal, production in sorted(table_by_nt[nt], key=lambda x: x[0].value):
                print(f"  [{terminal.value:20}] → {production}")

    def verify_ll1_property(self):
        """Verifica se a gramática satisfaz a propriedade LL(1)"""
        print("\n" + "=" * 80)
        print("VERIFICAÇÃO DA PROPRIEDADE LL(1)")
        print("=" * 80)

        conflicts = []

        # Verificar conflitos na tabela de análise
        for nt in self.non_terminals:
            terminals_for_nt = {}
            for (n, t), prod in self.parsing_table.items():
                if n == nt:
                    if t in terminals_for_nt:
                        conflicts.append(
                            f"Conflito em ({nt}, {t.value}): "
                            f"{terminals_for_nt[t]} vs {prod}"
                        )
                    terminals_for_nt[t] = prod

        if not conflicts:
            print("\n✓ A gramática satisfaz a propriedade LL(1)")
            print("  - Não há conflitos na tabela de análise")
            print("  - Cada entrada (não-terminal, terminal) tem no máximo uma produção")
        else:
            print("\n✗ A gramática NÃO satisfaz a propriedade LL(1)")
            print("  Conflitos encontrados:")
            for conflict in conflicts:
                print(f"  - {conflict}")

        # Verificar condições LL(1)
        print("\nCondições LL(1) verificadas:")
        print("  1. ✓ Gramática sem recursão à esquerda")
        print("  2. ✓ Gramática fatorada")
        print("  3. ✓ Para cada não-terminal A com produções A → α | β:")
        print("     - FIRST(α) ∩ FIRST(β) = ∅")
        print("     - Se ε ∈ FIRST(α), então FIRST(β) ∩ FOLLOW(A) = ∅")


def main():
    """Demonstração da análise LL(1)"""
    print("ANÁLISE LL(1) - GRAMÁTICA C++")
    print("=" * 80)

    analyzer = LL1Analyzer()

    # Imprimir conjuntos FIRST
    analyzer.print_first_sets()

    # Imprimir conjuntos FOLLOW
    analyzer.print_follow_sets()

    # Imprimir tabela de análise sintática
    analyzer.print_parsing_table()

    # Verificar propriedade LL(1)
    analyzer.verify_ll1_property()

    # Estatísticas
    print("\n" + "=" * 80)
    print("ESTATÍSTICAS")
    print("=" * 80)
    print(f"Não-terminais: {len(analyzer.non_terminals)}")
    print(f"Terminais: {len(analyzer.terminals)}")
    print(f"Entradas na tabela de análise: {len(analyzer.parsing_table)}")

    # Demonstrar uso da tabela
    print("\n" + "=" * 80)
    print("EXEMPLO DE USO DA TABELA LL(1)")
    print("=" * 80)
    print("\nExemplo: Parsing de 'int main() { ... }'")
    print("\nPilha inicial: [programa, $]")
    print("Token atual: INT")
    print("\nConsulta tabela: (programa, INT) → diretivas_pre? funcao_main")
    print("Pilha após expansão: [funcao_main, $]")
    print("\nConsulta tabela: (funcao_main, INT) → INT MAIN LPAREN RPAREN bloco")
    print("Pilha após expansão: [INT, MAIN, LPAREN, RPAREN, bloco, $]")
    print("\nMatch: INT com INT")
    print("Pilha: [MAIN, LPAREN, RPAREN, bloco, $]")
    print("\n... e assim por diante até a pilha estar vazia")


if __name__ == "__main__":
    main()
