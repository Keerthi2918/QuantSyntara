#include "order_book.hpp"
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

int main(int argc, char** argv) {
    std::size_t order_count = 100000;
    std::string csv_path = "latencyx_results.csv";
    if (argc > 1) order_count = static_cast<std::size_t>(std::stoull(argv[1]));
    if (argc > 2) csv_path = argv[2];
    if (order_count == 0 || order_count > 5000000) {
        std::cerr << "Order count must be between 1 and 5,000,000.\n";
        return 2;
    }

    quantengine::OrderBook book;
    std::vector<double> latency_us;
    latency_us.reserve(order_count);
    const auto total_start = std::chrono::steady_clock::now();
    for (std::size_t i = 0; i < order_count; ++i) {
        const auto start = std::chrono::steady_clock::now();
        const auto side = (i % 2 == 0) ? quantengine::Side::Buy : quantengine::Side::Sell;
        const std::int64_t price = (i % 2 == 0) ? 99 : 101;
        book.submit({static_cast<std::uint64_t>(i + 1), side, price, 1});
        const auto end = std::chrono::steady_clock::now();
        latency_us.push_back(std::chrono::duration<double, std::micro>(end - start).count());
    }
    const auto total_end = std::chrono::steady_clock::now();
    std::sort(latency_us.begin(), latency_us.end());
    const auto percentile = [&](double p) {
        const auto index = static_cast<std::size_t>(p * static_cast<double>(latency_us.size() - 1));
        return latency_us[index];
    };
    const double total_seconds = std::chrono::duration<double>(total_end - total_start).count();
    const double throughput = static_cast<double>(order_count) / total_seconds;
    const double mean = std::chrono::duration<double, std::micro>(total_end - total_start).count()
                        / static_cast<double>(order_count);

    std::ofstream csv(csv_path);
    if (!csv) { std::cerr << "Could not open CSV output: " << csv_path << '\n'; return 3; }
    csv << "metric,value\n"
        << "orders," << order_count << '\n'
        << "throughput_orders_per_second," << throughput << '\n'
        << "mean_total_elapsed_us_per_order," << mean << '\n'
        << "p50_submit_latency_us," << percentile(0.50) << '\n'
        << "p95_submit_latency_us," << percentile(0.95) << '\n'
        << "p99_submit_latency_us," << percentile(0.99) << '\n';
    std::cout << "LATENCYX benchmark\nOrders: " << order_count
              << "\nThroughput (orders/s): " << throughput
              << "\nP50 (us): " << percentile(0.50)
              << "\nP95 (us): " << percentile(0.95)
              << "\nP99 (us): " << percentile(0.99)
              << "\nCSV: " << csv_path << '\n';
    return 0;
}
