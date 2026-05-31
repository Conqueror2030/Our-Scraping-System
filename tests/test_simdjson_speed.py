import pytest
import simdjson
import time
import json
import re

# Mock the parser similarly to dragnet_omni_scanner
parser = simdjson.Parser()
intent_pattern = re.compile(rb'(?i)(help wanted|struggling with|bottleneck|broken workflow|need a developer|pain in the ass)')

# Generate a large array of dummy payloads to simulate high throughput
def generate_mock_payloads(count=100000):
    payloads = []
    # 98% noisy data
    for _ in range(int(count * 0.98)):
        payloads.append(b'{"type": "status", "content": "Just had coffee", "user": "test"}')
    # 2% high intent data
    for _ in range(int(count * 0.02)):
        payloads.append(b'{"type": "issue", "content": "I am struggling with my deployment bottleneck", "user": "test2"}')
    return payloads

def test_hardware_level_regex_filter():
    """Test that the regex correctly and quickly filters bytes before JSON parsing."""
    noisy = b'{"type": "status", "content": "Just had coffee", "user": "test"}'
    intent = b'{"type": "issue", "content": "I am struggling with my deployment bottleneck", "user": "test2"}'

    assert not intent_pattern.search(noisy)
    assert intent_pattern.search(intent)

def test_simdjson_parsing_speed():
    """Benchmark parsing speed. Fails if processing takes too long."""
    payloads = generate_mock_payloads(count=50000) # 50k messages

    start_time = time.time()

    found_intent = 0
    for raw_bytes in payloads:
        # 1. Regex fast-fail
        if not intent_pattern.search(raw_bytes):
            continue

        # 2. simdjson parsing
        try:
            parsed = simdjson.loads(raw_bytes)
            content = parsed.get("content", "")
            if isinstance(content, str):
                 content = content.encode('utf-8')

            if content and intent_pattern.search(content):
                found_intent += 1
        except Exception as e:
            pass

    duration = time.time() - start_time

    # 2% of 50k is 1000
    assert found_intent == 1000

    # Assert execution speed is incredibly fast (< 1.5 seconds for 50k payloads, though standard hardware often does this in <0.2s)
    print(f"\\n[BENCHMARK] Processed {len(payloads)} payloads in {duration:.4f} seconds.")
    assert duration < 1.5, f"Parsing was too slow: {duration} seconds."
