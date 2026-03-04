# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Generic, Iterable, Iterator, TypeVar, Union
from typing_extensions import Self

T = TypeVar("T")
U = TypeVar("U")


class TwoWayUniqueMap(Generic[T, U]):
    """
    A map where all keys are unique and all values are unique independently.
    You can access this map by the key or the value (put, update, delete, ...)
    """

    def __init__(self, values: Union[dict[T, U], None] = None):
        self._dict: dict[T, U] = {}
        self._reverseDict: dict[U, T] = {}
        if values is not None:
            for key, value in values.items():
                self.__setitem__(key, value)

    def __setitem__(self, key: T, value: U):
        if key in self._dict:
            del self._dict[key]
        if value in self._reverseDict:
            del self._reverseDict[value]
        self._dict.__setitem__(key, value)
        self._reverseDict.__setitem__(value, key)

    def __setreverseitem__(self, key: U, value: T):
        if value in self._dict:
            del self._dict[value]
        if key in self._reverseDict:
            del self._reverseDict[key]
        self._dict.__setitem__(value, key)
        self._reverseDict.__setitem__(key, value)

    def __getitem__(self, key: T):
        return self._dict[key]

    def __getreverseitem__(self, key: U):
        return self._reverseDict[key]

    def __keys__(self):
        return self._dict.keys()

    def __values__(self):
        return self._reverseDict.keys()

    def __str__(self) -> str:
        return self._dict.__str__()

    def __ror__(self, __value: Self) -> Self:
        return TwoWayUniqueMap(self._dict.__ror__(__value._dict))

    def __or__(self, __value: Self) -> Self:
        return TwoWayUniqueMap(self._dict.__or__(__value._dict))

    def __reversed__(self) -> Iterator[T]:
        return self._dict.__reversed__()

    def __reversereversed__(self) -> Iterator[U]:
        return self._reverseDict.__reversed__()

    def __repr__(self) -> str:
        return self._dict.__repr__()

    def __iter__(self) -> Iterator[T]:
        return self._dict.__iter__()

    def __reverseiter___(self) -> Iterator[U]:
        return self._reverseDict.__iter__()

    def __ior__(self, __value: Iterable[tuple[T, U]]) -> Self:
        for key, value in __value:
            self.__setitem__(key, value)
        return self

    def __eq__(self, __value: object) -> bool:
        if isinstance(__value, TwoWayUniqueMap[U, T]) and isinstance(
            __value._dict, dict[T, U]
        ):
            return self._dict.__eq__(__value._dict) and self._reverseDict.__eq__(
                __value._reverseDict
            )
        return NotImplemented

    def __delitem__(self, __key: T) -> None:
        value = self._dict.pop(__key)
        del self._reverseDict[value]

    def __reversedelitem__(self, __key: U) -> None:
        value = self._reverseDict.pop(__key)
        del self._dict[value]

    def __contains__(self, __key: object) -> bool:
        return self._dict.__contains__(__key)

    def __reversecontains__(self, __key: object) -> bool:
        return self._reverseDict.__contains__(__key)

    def keys(self):
        return self.__keys__()

    def values(self):
        return self.__values__()

    def get(self, key: T):
        return self.__getitem__(key)

    def getReverse(self, key: U):
        return self.__getreverseitem__(key)
