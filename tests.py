import sys
sys.stdout.reconfigure(encoding='utf-8')

from lexer import Lexer, LexicalError, TokenType
from parser import Parser, SyntaxError
from slr import SLRAnalyzer
from main import analyze_code


class TestSuite:
    """Classe utilitária para execução sequencial dos testes"""

    def __init__(self) -> None:
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0

    def run_test(self, test_name: str, code: str, should_pass: bool, test_type: str = "both") -> None:
        print(f"\n{'=' * 70}")
        print(f"TESTE: {test_name}")
        print(f"{'=' * 70}")
        print("Código:")
        print(code)
        print(f"Resultado esperado: {'SUCESSO' if should_pass else 'FALHA'}")
        print("-" * 70)

        self.total_tests += 1

        try:
            lexer = Lexer()
            tokens = lexer.tokenize(code)

            if tokens[-1].type != TokenType.EOF:
                print("✗ Último token não é EOF")
                self.failed_tests += 1
                return
            else:
                print("✓ Token EOF presente no final da análise")

            if test_type in ("lexer", "both"):
                print("✓ Análise léxica: SUCESSO")
                if test_type == "lexer":
                    if should_pass:
                        print("✓ TESTE PASSOU")
                        self.passed_tests += 1
                    else:
                        print("✗ TESTE FALHOU (esperava erro léxico)")
                        self.failed_tests += 1
                    return

            if test_type in ("parser", "both"):
                parser = Parser(tokens)
                parse_tree = parser.parse()
                if parse_tree:
                    print("✓ Análise sintática: SUCESSO")
                    if should_pass:
                        print("✓ TESTE PASSOU")
                        self.passed_tests += 1
                    else:
                        print("✗ TESTE FALHOU (esperava erro sintático)")
                        self.failed_tests += 1
                else:
                    print("✗ Análise sintática: FALHA")
                    if should_pass:
                        print("✗ TESTE FALHOU")
                        self.failed_tests += 1
                    else:
                        print("✓ TESTE PASSOU")
                        self.passed_tests += 1

        except LexicalError as error:
            print(f"✗ Erro léxico: {error}")
            if not should_pass and test_type in ("lexer", "both"):
                print("✓ TESTE PASSOU")
                self.passed_tests += 1
            else:
                print("✗ TESTE FALHOU")
                self.failed_tests += 1

        except SyntaxError as error:
            print(f"✗ Erro sintático: {error}")
            if not should_pass and test_type in ("parser", "both"):
                print("✓ TESTE PASSOU")
                self.passed_tests += 1
            else:
                print("✗ TESTE FALHOU")
                self.failed_tests += 1

    def print_summary(self) -> None:
        print(f"\n{'=' * 70}")
        print("RESUMO DOS TESTES")
        print(f"{'=' * 70}")
        print(f"Total de testes: {self.total_tests}")
        print(f"Testes aprovados: {self.passed_tests}")
        print(f"Testes falharam: {self.failed_tests}")
        taxa = (self.passed_tests / self.total_tests) * 100 if self.total_tests else 0.0
        print(f"Taxa de sucesso: {taxa:.1f}%")
        print(f"{'=' * 70}")


def main() -> None:
    suite = TestSuite()

    print("EXECUTANDO TESTES DE ANÁLISE LÉXICA")
    print("=" * 90)

    suite.run_test(
        "Tipos e literais válidos",
        """
        #include <iostream>
        int main() {
            double media = 10.5;
            char inicial = 'Z';
            bool ativo = true;
            string nome = "Ana";
            return 0;
        }
        """,
        True,
        "lexer",
    )

    suite.run_test(
        "Operadores de deslocamento e resolução de escopo",
        """
        int main() {
            std::cout << "Hello";
            std::cin >> valor;
            valor = valor >> 1;
            return valor;
        }
        """,
        True,
        "lexer",
    )

    suite.run_test(
        "Diretivas e comentários",
        """
        #include <vector>
        // Comentário simples
        int main() {
            // Outro comentário
            return 0; // Final
        }
        """,
        True,
        "lexer",
    )

    suite.run_test(
        "Caracter inválido",
        "int main() { int x = 10@; return 0; }",
        False,
        "lexer",
    )

    suite.run_test(
        "String não fechada",
        'int main() { string msg = "Erro; return 0; }',
        False,
        "lexer",
    )

    print("\nEXECUTANDO TESTES DE ANÁLISE SINTÁTICA")
    print("=" * 90)

    suite.run_test(
        "Programa completo",
        """
        #include <iostream>

        int main() {
            double media = 12.5;
            int contador = 0;

            for (int i = 0; i < 3; ++i) {
                contador = contador + i;
            }

            if (contador >= 3 && media > 10.0) {
                std::cout << "Ativo";
            } else {
                std::cout << "Inativo";
            }

            while (contador > 0) {
                --contador;
            }

            return 0;
        }
        """,
        True,
    )

    suite.run_test(
        "Expressões e retorno",
        """
        int main() {
            int resultado = 10;
            resultado = resultado << 1;
            std::cout << resultado;
            return resultado;
        }
        """,
        True,
    )

    suite.run_test(
        "Sintaxe inválida - for sem parêntese",
        """
        int main() {
            for (int i = 0; i < 3; ++i {
                std::cout << i;
            }
            return 0;
        }
        """,
        False,
    )

    suite.run_test(
        "Sintaxe inválida - return sem ponto e vírgula",
        """
        int main() {
            return 0
        }
        """,
        False,
    )

    suite.print_summary()

    print(f"\n{'=' * 90}")
    print("Demonstração detalhada com análise léxica e sintática")
    print(f"{'=' * 90}")

    demo = """
    #include <iostream>

    int main() {
        double media = 12.5;
        int contador = 0;

        for (int i = 0; i < 3; ++i) {
            contador = contador + i;
        }

        if (contador >= 3 && media > 10.0) {
            std::cout << "Ativo";
        } else {
            std::cout << "Inativo";
        }

        while (contador > 0) {
            --contador;
        }

        return contador;
    }
    """

    success, tokens, _ = analyze_code(demo, show_tokens=True, show_tree=True)

    print(f"\n{'=' * 90}")
    print("Demonstração do analisador SLR(1)")
    print(f"{'=' * 90}")

    if success and tokens is not None:
        slr_analyzer = SLRAnalyzer()
        try:
            if slr_analyzer.parse(tokens):
                print("✓ Parsing SLR(1) concluído com sucesso!")
        except SyntaxError as error:
            print(f"✗ Erro SLR(1): {error}")


if __name__ == "__main__":
    main()