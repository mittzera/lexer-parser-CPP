"""Implementação do analisador SLR(1) para a gramática gerada."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

from grammar_transformer import EPSILON
from lexer import Token, TokenType
from ll1 import LL1Analyzer, Symbol


@dataclass(frozen=True)
class LR0Item:
    head: str
    production: Tuple[Symbol, ...]
    dot: int

    def next_symbol(self) -> Optional[Symbol]:
        if self.dot < len(self.production):
            return self.production[self.dot]
        return None

    def advance(self) -> "LR0Item":
        return LR0Item(self.head, self.production, self.dot + 1)

    def is_complete(self) -> bool:
        return self.dot >= len(self.production)


class SLRAnalyzer:
    """Constrói a coleção LR(0) e as tabelas ACTION/GOTO."""

    def __init__(self, ll1: Optional[LL1Analyzer] = None) -> None:
        self.ll1 = ll1 or LL1Analyzer()
        self.start_symbol = self.ll1.start_symbol
        self.augmented_start = f"{self.start_symbol}'"

        self.grammar: Dict[str, List[Tuple[Symbol, ...]]] = {}
        for non_terminal, productions in self.ll1.grammar.items():
            converted: List[Tuple[Symbol, ...]] = []
            for production in productions:
                filtered = tuple(symbol for symbol in production if symbol != EPSILON)
                converted.append(filtered)
            self.grammar[non_terminal] = converted
        self.grammar[self.augmented_start] = [(self.start_symbol,)]

        self.terminals = [token for token in self.ll1.terminals if token != TokenType.EOF]
        self.terminals.append(TokenType.EOF)
        self.non_terminals = list(self.ll1.non_terminals)
        self.non_terminals.append(self.augmented_start)
        self.follow = self.ll1.follow

        self.collection: List[Tuple[LR0Item, ...]] = []
        self.action: Dict[Tuple[int, TokenType], Tuple[str, Optional[Tuple[str, Tuple[Symbol, ...]]]]] = {}
        self.goto: Dict[Tuple[int, str], int] = {}
        self.conflicts: List[str] = []

        self._build_canonical_collection()
        self._build_tables()

    # ------------------------------------------------------------------
    # Canonical collection
    # ------------------------------------------------------------------
    def _initial_item(self) -> LR0Item:
        production = self.grammar[self.augmented_start][0]
        return LR0Item(self.augmented_start, production, 0)

    def _closure(self, items: Sequence[LR0Item]) -> Tuple[LR0Item, ...]:
        closure = {item for item in items}
        changed = True
        while changed:
            changed = False
            for item in list(closure):
                symbol = item.next_symbol()
                if isinstance(symbol, str) and symbol in self.grammar:
                    for production in self.grammar[symbol]:
                        new_item = LR0Item(symbol, production, 0)
                        if new_item not in closure:
                            closure.add(new_item)
                            changed = True
        return tuple(sorted(closure, key=self._item_sort_key))

    def _goto(self, items: Tuple[LR0Item, ...], symbol: Symbol) -> Tuple[LR0Item, ...]:
        advanced = [item.advance() for item in items if item.next_symbol() == symbol]
        if not advanced:
            return tuple()
        return self._closure(advanced)

    def _build_canonical_collection(self) -> None:
        start = self._closure([self._initial_item()])
        states = [start]
        state_index = {start: 0}
        index = 0

        while index < len(states):
            state = states[index]
            symbols = {item.next_symbol() for item in state if item.next_symbol() is not None}
            for symbol in symbols:
                target = self._goto(state, symbol)
                if not target:
                    continue
                if target not in state_index:
                    state_index[target] = len(states)
                    states.append(target)
            index += 1

        self.collection = states
        self.state_index = state_index

    # ------------------------------------------------------------------
    # Table construction
    # ------------------------------------------------------------------
    def _build_tables(self) -> None:
        for state_id, items in enumerate(self.collection):
            for item in items:
                next_symbol = item.next_symbol()
                if isinstance(next_symbol, TokenType):
                    target = self._goto(items, next_symbol)
                    if target:
                        target_id = self.state_index[target]
                        self._register_action(state_id, next_symbol, ("shift", target_id))
                elif isinstance(next_symbol, str):
                    target = self._goto(items, next_symbol)
                    if target:
                        target_id = self.state_index[target]
                        self.goto[(state_id, next_symbol)] = target_id
                else:  # item complete
                    if item.head == self.augmented_start:
                        self._register_action(state_id, TokenType.EOF, ("accept", None))
                    else:
                        production = item.production
                        for terminal in self.follow[item.head]:
                            self._register_action(
                                state_id,
                                terminal,
                                ("reduce", (item.head, production)),
                            )

    def _register_action(
        self,
        state: int,
        terminal: TokenType,
        action: Tuple[str, Optional[Tuple[str, Tuple[Symbol, ...]]]],
    ) -> None:
        key = (state, terminal)
        if key in self.action and self.action[key] != action:
            existing = self.action[key]
            self.conflicts.append(
                f"Conflito em estado {state} com {terminal.name}: {existing} vs {action}"
            )
        self.action[key] = action

    @staticmethod
    def _item_sort_key(item: LR0Item) -> Tuple[str, Tuple[str, ...], int]:
        def symbol_key(symbol: Symbol) -> str:
            if isinstance(symbol, TokenType):
                return f"T:{symbol.name}"
            return f"N:{symbol}"

        production_key = tuple(symbol_key(symbol) for symbol in item.production)
        return (item.head, production_key, item.dot)

    # ------------------------------------------------------------------
    # Parsing
    # ------------------------------------------------------------------
    def parse(self, tokens: List[Token]) -> bool:
        stack: List[int] = [0]
        index = 0

        while True:
            state = stack[-1]
            token = tokens[index]
            action = self.action.get((state, token.type))
            if action is None:
                raise SyntaxError(f"Erro SLR em estado {state} com token {token.type.name}")

            kind, payload = action
            if kind == "shift":
                stack.append(payload)  # payload é o estado destino
                index += 1
            elif kind == "reduce":
                head, body = payload
                if body:
                    for _ in range(len(body)):
                        stack.pop()
                goto_state = self.goto.get((stack[-1], head))
                if goto_state is None:
                    raise SyntaxError(f"Goto indefinido para {head} no estado {stack[-1]}")
                stack.append(goto_state)
            elif kind == "accept":
                return True

    # ------------------------------------------------------------------
    # Helpers de apresentação
    # ------------------------------------------------------------------
    def action_table(self) -> Dict[Tuple[int, TokenType], Tuple[str, Optional[Tuple[str, Tuple[Symbol, ...]]]]]:
        return self.action

    def goto_table(self) -> Dict[Tuple[int, str], int]:
        return self.goto

    def canonical_collection(self) -> List[Tuple[LR0Item, ...]]:
        return self.collection


def main() -> None:
    from lexer import Lexer

    analyzer = SLRAnalyzer()
    print(f"Estados LR(0): {len(analyzer.canonical_collection())}")
    print(f"Conflitos: {len(analyzer.conflicts)}")

    lexer = Lexer()
    code = """
    int main() {
        int x = 0;
        x = x + 1;
        return x;
    }
    """
    tokens = lexer.tokenize(code)
    if analyzer.parse(tokens):
        print("✓ Parsing SLR(1) concluído")


if __name__ == "__main__":
    main()
