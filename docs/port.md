# Reproducing the offline checks

The evaluator, recorder, replay checks and independent scoring reference use
Blood. The speed chart preserves the original comparison with the old Python
version. The build does not need that runtime.

Follow the [guide](guide.md#reproduce-the-checks) to check the examples,
20,000 generated rows and the recorded CSV. Run `./hd wire-check` to test
stream timing and incomplete replies against a local fake server. This
does not test a live provider.
