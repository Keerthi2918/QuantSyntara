#include "order_book.hpp"
#include <stdexcept>

namespace quantengine {
void OrderBook::rest(const Order& order) {
    if (order.side == Side::Buy) bids_[order.price].push_back(order);
    else asks_[order.price].push_back(order);
}

std::vector<Trade> OrderBook::submit(const Order& input) {
    if (input.id == 0 || input.price <= 0 || input.quantity <= 0)
        throw std::invalid_argument("Order ID, price and quantity must be positive");
    if (used_ids_.count(input.id)) throw std::invalid_argument("Duplicate order ID");
    used_ids_.insert(input.id);
    Order incoming = input;
    std::vector<Trade> trades;

    if (incoming.side == Side::Buy) {
        while (incoming.quantity > 0 && !asks_.empty()) {
            auto level = asks_.begin();
            if (level->first > incoming.price) break;
            Order& resting = level->second.front();
            const auto quantity = incoming.quantity < resting.quantity ? incoming.quantity : resting.quantity;
            trades.push_back({incoming.id, resting.id, resting.price, quantity});
            incoming.quantity -= quantity;
            resting.quantity -= quantity;
            if (resting.quantity == 0) level->second.pop_front();
            if (level->second.empty()) asks_.erase(level);
        }
    } else {
        while (incoming.quantity > 0 && !bids_.empty()) {
            auto level = bids_.begin();
            if (level->first < incoming.price) break;
            Order& resting = level->second.front();
            const auto quantity = incoming.quantity < resting.quantity ? incoming.quantity : resting.quantity;
            trades.push_back({resting.id, incoming.id, resting.price, quantity});
            incoming.quantity -= quantity;
            resting.quantity -= quantity;
            if (resting.quantity == 0) level->second.pop_front();
            if (level->second.empty()) bids_.erase(level);
        }
    }
    if (incoming.quantity > 0) rest(incoming);
    return trades;
}

std::optional<std::int64_t> OrderBook::best_bid() const {
    if (bids_.empty()) return std::nullopt;
    return bids_.begin()->first;
}
std::optional<std::int64_t> OrderBook::best_ask() const {
    if (asks_.empty()) return std::nullopt;
    return asks_.begin()->first;
}
std::size_t OrderBook::resting_order_count() const {
    std::size_t count = 0;
    for (const auto& level : bids_) count += level.second.size();
    for (const auto& level : asks_) count += level.second.size();
    return count;
}
}
