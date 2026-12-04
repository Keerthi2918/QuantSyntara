#ifndef QuantEngine_ORDER_BOOK_HPP
#define QuantEngine_ORDER_BOOK_HPP

#include <cstdint>
#include <deque>
#include <functional>
#include <map>
#include <optional>
#include <set>
#include <vector>

namespace quantengine {
enum class Side { Buy, Sell };
struct Order { std::uint64_t id{}; Side side{}; std::int64_t price{}; std::int64_t quantity{}; };
struct Trade { std::uint64_t buy_order_id{}; std::uint64_t sell_order_id{}; std::int64_t price{}; std::int64_t quantity{}; };

// Educational price-time-priority limit order book. Prices use integer ticks.
class OrderBook {
public:
    std::vector<Trade> submit(const Order& order);
    std::optional<std::int64_t> best_bid() const;
    std::optional<std::int64_t> best_ask() const;
    std::size_t resting_order_count() const;
private:
    using Queue = std::deque<Order>;
    std::map<std::int64_t, Queue, std::greater<std::int64_t>> bids_;
    std::map<std::int64_t, Queue> asks_;
    std::set<std::uint64_t> used_ids_;
    void rest(const Order& order);
};
}
#endif
