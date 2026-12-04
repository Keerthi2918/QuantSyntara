#include "order_book.hpp"
#include <iostream>

int main() {
    quantengine::OrderBook book;
    book.submit({1, quantengine::Side::Sell, 101, 5});
    book.submit({2, quantengine::Side::Sell, 102, 3});
    const auto trades = book.submit({3, quantengine::Side::Buy, 102, 6});

    std::cout << "QUANTCORE limit order book demo\n";
    for (const auto& trade : trades) {
        std::cout << "Trade: buy=" << trade.buy_order_id
                  << " sell=" << trade.sell_order_id
                  << " price=" << trade.price
                  << " quantity=" << trade.quantity << '\n';
    }
    std::cout << "Resting orders: " << book.resting_order_count() << '\n';
    return 0;
}
