"""
Compilador para C++ - Integração do analisador léxico e sintático

Este arquivo demonstra a integração completa entre o analisador léxico (scanner)
e o analisador sintático (parser) para C++ definida no projeto.
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')

from lexer import Lexer, LexicalError
from parser import Parser, print_ast


def analyze_code(source_code: str, show_tokens: bool = True, show_tree: bool = True):
    """
    Analisa o código fonte realizando análise léxica e sintática
    
    Args:
        source_code: Código fonte em nosso C++
        show_tokens: Se True, exibe a tabela de tokens
        show_tree: Se True, exibe a árvore de derivação LL(1)
    """
    print("COMPILADOR C++")
    print("="*60)
    
    print("\nCÓDIGO FONTE:")
    print("-"*40)
    print(source_code)
    
    # ANÁLISE LÉXICA
    print("\n" + "="*60)
    print("ANÁLISE LÉXICA (SCANNER)")
    print("="*60)
    
    lexer = Lexer()
    
    try:
        tokens = lexer.tokenize(source_code)
        
        if show_tokens:
            lexer.print_tokens(tokens)
        
        print(f"\n✓ Análise léxica concluída com sucesso!")
        print(f"  Total de tokens gerados: {len(tokens) - 1}")  
        
        print("\n" + "="*60)
        print("FASE 2: ANÁLISE SINTÁTICA (PARSER)")
        print("="*60)
        
        parser = Parser(tokens)
        parse_tree = parser.parse()

        if parse_tree:
            print("✓ Análise sintática concluída com sucesso!")

            if show_tree:
                print("\nÁRVORE DE DERIVAÇÃO LL(1):")
                print("-"*40)
                print_ast(parse_tree)
            
            print("\n" + "="*60)
            print("COMPILAÇÃO CONCLUÍDA COM SUCESSO!")
            print("="*60)

            return True, tokens, parse_tree
        else:
            print("✗ Falha na análise sintática!")
            return False, tokens, None
            
    except LexicalError as e:
        print(f"✗ ERRO LÉXICO: {e}")
        return False, None, None


def main():
    """Função principal com exemplos de código"""
    
    # Código válido
    print("CÓDIGO VÁLIDO")
    print("="*60)
    
    valid_code = """
    #include <iostream>

    int main() {
        double media = 12.5;
        int contador = 0;
        bool ativo = true;
        char inicial = 'A';

        for (int i = 0; i < 3; ++i) {
            contador = contador + i;
        }

        if (contador >= 3 && ativo) {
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
    
    success, tokens, parse_tree = analyze_code(valid_code)
    
    if success:
        print("\n\nRELATÓRIO DE ANÁLISE:")
        print("-"*30)
        print("• Lexemas identificados corretamente")
    print("• Estrutura sintática compatível com C++")
    print("• Declarações de variáveis (incluindo double, char, bool) válidas")
    print("• Estruturas de controle (if/else, while, for) reconhecidas")
    print("• Operadores lógicos, relacionais e de deslocamento analisados")
    
    # Código com erro léxico
    print("\n\n" + "="*80)
    print("CÓDIGO COM ERRO LÉXICO")
    print("="*80)
    
    lexical_error_code = """
    int main() {
        int x = 10@; // Caracter inválido '@'
        return 0;
    }
    """
    
    analyze_code(lexical_error_code, show_tokens=False, show_tree=False)
    
    # Código com erro sintático
    print("\n\n" + "="*80)
    print("CÓDIGO COM ERRO SINTÁTICO")
    print("="*80)
    
    syntax_error_code = """
    int main() {
        for (int i = 0; i < 3; ++i {
            std::cout << i;
        }
        return 0;
    }
    """
    
    analyze_code(syntax_error_code, show_tokens=False, show_tree=False)
    
    # Expressões regulares utilizadas
    print("\n\n" + "="*80)
    print("EXPRESSÕES REGULARES UTILIZADAS NO ANALISADOR LÉXICO")
    print("="*80)
    print("• Identificadores:     [a-zA-Z_][a-zA-Z0-9_]*")
    print("• Números inteiros:    [0-9]+")
    print("• Números decimais:    [0-9]+\\.[0-9]+")
    print("• Strings:             \"([^\"\\\\]|\\\\.)*\"")
    print("• Caracteres:         '([^'\\\\]|\\\\.)'")
    print("• Comentários:         //.*")
    print("• Diretivas:          #\\s*[a-zA-Z_][^\\n]*")
    
    # Gramática
    print("\n\n" + "="*80)
    print("GRAMÁTICA LIVRE DE CONTEXTO C++")
    print("="*80)
    grammar = """
    programa                     ::= diretivas_pre funcao_main
    diretivas_pre                 ::= PREPROCESSOR diretivas_pre | ε
    funcao_main                   ::= INT MAIN LPAREN RPAREN bloco
    bloco                         ::= LBRACE declaracoes RBRACE
    declaracoes                   ::= declaracao declaracoes | ε

    declaracao                    ::= declaracao_variavel
                                     | comando_if
                                     | comando_while
                                     | comando_for
                                     | comando_return
                                     | bloco
                                     | expressao SEMICOLON
                                     | SEMICOLON

    declaracao_variavel           ::= tipo identificador declaracao_variavel_prime SEMICOLON
    declaracao_variavel_prime     ::= ASSIGN expressao | ε
    tipo                          ::= INT | FLOAT | DOUBLE | CHAR | BOOL | STRING

    comando_if                    ::= IF LPAREN expressao RPAREN bloco comando_if_prime
    comando_if_prime              ::= ELSE bloco | ε
    comando_while                 ::= WHILE LPAREN expressao RPAREN bloco
    comando_for                   ::= FOR LPAREN comando_for_init SEMICOLON comando_for_cond SEMICOLON comando_for_incr RPAREN bloco
    comando_for_init              ::= declaracao_variavel_semicolonless | expressao | ε
    declaracao_variavel_semicolonless ::= tipo identificador declaracao_variavel_prime
    comando_for_cond              ::= expressao | ε
    comando_for_incr              ::= expressao | ε
    comando_return                ::= RETURN comando_return_prime SEMICOLON
    comando_return_prime          ::= expressao | ε

    expressao                     ::= atribuicao
    atribuicao                    ::= or_expr atribuicao_prime
    atribuicao_prime              ::= ASSIGN atribuicao | ε
    or_expr                       ::= and_expr or_expr_prime
    or_expr_prime                 ::= OR and_expr or_expr_prime | ε
    and_expr                      ::= igualdade and_expr_prime
    and_expr_prime                ::= AND igualdade and_expr_prime | ε
    igualdade                     ::= relacional igualdade_prime
    igualdade_prime               ::= EQUAL relacional igualdade_prime | NOT_EQUAL relacional igualdade_prime | ε
    relacional                    ::= shift relacional_prime
    relacional_prime              ::= LESS shift relacional_prime | LESS_EQUAL shift relacional_prime
                                     | GREATER shift relacional_prime | GREATER_EQUAL shift relacional_prime | ε
    shift                         ::= aditiva shift_prime
    shift_prime                   ::= SHIFT_LEFT aditiva shift_prime | SHIFT_RIGHT aditiva shift_prime | ε
    aditiva                       ::= multiplicativa aditiva_prime
    aditiva_prime                 ::= PLUS multiplicativa aditiva_prime | MINUS multiplicativa aditiva_prime | ε
    multiplicativa                ::= unaria multiplicativa_prime
    multiplicativa_prime          ::= MULTIPLY unaria multiplicativa_prime | DIVIDE unaria multiplicativa_prime | MODULO unaria multiplicativa_prime | ε
    unaria                        ::= PLUS unaria | MINUS unaria | NOT unaria | INCREMENT unaria | DECREMENT unaria | primario
    primario                      ::= literal | identificador | LPAREN expressao RPAREN
    literal                       ::= INTEGER_LITERAL | FLOAT_LITERAL | STRING_LITERAL | CHAR_LITERAL | BOOLEAN_LITERAL
    identificador                 ::= IDENTIFIER identificador_prime
    identificador_prime           ::= SCOPE_RESOLUTION IDENTIFIER identificador_prime | ε
    """
    print(grammar)


if __name__ == "__main__":
    main()