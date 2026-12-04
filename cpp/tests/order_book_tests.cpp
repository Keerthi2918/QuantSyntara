#include "order_book.hpp"
#include <cassert>
#include <iostream>
#include <stdexcept>

int main() {
    using namespace quantengine;
    OrderBook book;
    assert(!book.best_bid());
    assert(!book.best_ask());
    book.submit({1, Side::Sell, 101, 5});
    book.submit({2, Side::Sell, 102, 3});
    book.submit({3, Side::Buy, 100, 2});
    assert(book.best_bid() == 100);
    assert(book.best_ask() == 101);
    const auto trades = book.submit({4, Side::Buy, 102, 6});
    assert(trades.size() == 2);
    assert(trades[0].price == 101 && trades[0].quantity == 5);
    assert(trades[1].price == 102 && trades[1].quantity == 1);
    assert(book.best_ask() == 102);
    assert(book.resting_order_count() == 2);
    bool rejected = false;
    try { book.submit({4, Side::Buy, 99, 1}); } catch (const std::invalid_argument&) { rejected = true; }
    assert(rejected);
    rejected = false;
    try { book.submit({5, Side::Buy, 0, 1}); } catch (const std::invalid_argument&) { rejected = true; }
    assert(rejected);
    std::cout << "All QUANTCORE tests passed.\n";
}
