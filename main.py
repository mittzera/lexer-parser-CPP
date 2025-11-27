"""
Compilador para C++ - Integração do analisador léxico e sintático

Este arquivo demonstra a integração completa entre o analisador léxico (scanner)
e o analisador sintático (parser) para C++ definida no projeto.
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')

from lexer import Lexer, LexicalError
from parser import Parser, print_ast


def analyze_code(source_code: str, show_tokens: bool = True, show_ast: bool = True):
    """
    Analisa o código fonte realizando análise léxica e sintática
    
    Args:
        source_code: Código fonte em nosso C++
        show_tokens: Se True, exibe a tabela de tokens
        show_ast: Se True, exibe a árvore sintática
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
        ast = parser.parse()
        
        if ast:
            print("✓ Análise sintática concluída com sucesso!")
            
            if show_ast:
                print("\nÁRVORE SINTÁTICA ABSTRATA (AST):")
                print("-"*40)
                print_ast(ast)
            
            print("\n" + "="*60)
            print("COMPILAÇÃO CONCLUÍDA COM SUCESSO!")
            print("="*60)

            return True, tokens, ast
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
    
    success, tokens, ast = analyze_code(valid_code)
    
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
    
    analyze_code(lexical_error_code, show_tokens=False, show_ast=False)
    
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
    
    analyze_code(syntax_error_code, show_tokens=False, show_ast=False)
    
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
    programa           ::= diretivas_pre? funcao_main
    funcao_main        ::= INT MAIN LPAREN RPAREN bloco
    bloco              ::= LBRACE declaracoes RBRACE
    declaracoes        ::= declaracao declaracoes | ε

    declaracao         ::= declaracao_variavel
             | comando_if
             | comando_while
             | comando_for
             | comando_return
             | bloco
             | expressao SEMICOLON

    declaracao_variavel ::= tipo IDENTIFIER (ASSIGN expressao)? SEMICOLON
    tipo                ::= INT | FLOAT | DOUBLE | CHAR | BOOL | STRING

    comando_if         ::= IF LPAREN expressao RPAREN bloco (ELSE bloco)?
    comando_while      ::= WHILE LPAREN expressao RPAREN bloco
    comando_for        ::= FOR LPAREN declaracao_variavel? SEMICOLON
                 expressao? SEMICOLON expressao? RPAREN bloco
    comando_return     ::= RETURN expressao? SEMICOLON

    expressao          ::= atribuicao
    atribuicao         ::= identificador ASSIGN atribuicao | expressao_logica
    expressao_logica   ::= expressao_logica OR expressao_logica
             | expressao_logica AND expressao_logica
             | expressao_relacional
    expressao_relacional ::= expressao_relacional op_relacional expressao_relacional
               | expressao_shift
    expressao_shift    ::= expressao_shift (SHIFT_LEFT | SHIFT_RIGHT) expressao_shift
             | expressao_aditiva
    expressao_aditiva  ::= expressao_aditiva (PLUS | MINUS) expressao_aditiva
             | expressao_multiplicativa
    expressao_multiplicativa ::= expressao_multiplicativa (MULTIPLY | DIVIDE | MODULO) expressao_multiplicativa
                   | expressao_unaria
    expressao_unaria   ::= (PLUS | MINUS | NOT | INCREMENT | DECREMENT) expressao_unaria | primario
    primario           ::= literal | identificador | LPAREN expressao RPAREN
    identificador      ::= IDENTIFIER (SCOPE_RESOLUTION IDENTIFIER)*
    """
    print(grammar)


if __name__ == "__main__":
    main()