from collections.abc import Mapping
from functools import partial

from .syntax import (
    Abstraction,
    Application,
    Arrow,
    Branch,
    Identifier,
    Immediate,
    Int,
    Join,
    Primitive,
    Product,
    Program,
    Project,
    Reference,
    Sole,
    Term,
    Trivial,
    Type,
)


def equivalent(
    t1: Type,
    t2: Type,
) -> bool:
    recur = partial(equivalent)

    match t1, t2:
        case Arrow(domain=d1, codomain=c1), Arrow(domain=d2, codomain=c2):
            return (
                recur(d1, d2)  # domain
                and recur(c1, c2)  # codomain
            )

        case Int(), Int():
            return True

        case Trivial(), Trivial():
            return True

        case Product(components=cs1), Product(components=cs2):
            return (
                len(cs1) == len(cs2)  #
                and all(recur(c1, c2) for c1, c2 in zip(cs1, cs2))  #
            )

        case _:
            return False


def check_term(
    term: Term,
    expected: Type,
    gamma: Mapping[Identifier, Type],
) -> Type:
    infer = partial(infer_term, gamma=gamma)

    actual = infer(term)
    if not equivalent(actual, expected):
        raise ValueError()

    return actual


def infer_term(
    term: Term,
    gamma: Mapping[Identifier, Type],
) -> Type:
    _infer = partial(infer_term, gamma=gamma)
    _check = partial(check_term, gamma=gamma)

    match term:
        case Reference(name=name):
            match gamma.get(name):
                case None:
                    raise ValueError(f"unknown variable: {name}")

                case type:
                    return type

        case Abstraction(parameter=parameter, domain=domain, body=body):
            return Arrow(
                domain=domain,
                codomain=_infer(body, gamma={**gamma, parameter: domain}),
            )

        case Application(target=target, argument=argument):
            match _infer(target):
                case Arrow(domain=domain, codomain=codomain):
                    _check(argument, domain)
                    return codomain

                case target_type:
                    raise ValueError(f"expected {target} to be {Arrow} not {target_type}")

        case Immediate():
            return Int()

        case Primitive(operator=operator, left=left, right=right):
            match operator:
                case "+" | "-" | "*":
                    _check(left, Int())
                    _check(right, Int())
                    return Int()

        case Branch(operator=operator, left=left, right=right, consequent=consequent, otherwise=otherwise):
            match operator:
                case "<" | "==":
                    _check(left, Int())
                    _check(right, Int())
                    _check(consequent, ...)
                    _check(otherwise, ...)
                    return ...

        case Sole():
            return Trivial()

        case Join(components=components):
            return Product(components=[_infer(component) for component in components])

        case Project(target=target, index=index):
            match _infer(target):
                case Product(components=components):
                    if index not in range(len(components)):
                        raise ValueError()

                    return components[index]

                case target_type:
                    raise ValueError(f"expected {target} to be {Product} not {target_type}")


def check_program(
    program: Program,
) -> None:
    match program:
        case Program(parameters=parameters, body=body):  # pragma: no branch
            check_term(body, Int(), dict.fromkeys(parameters, Int()))
