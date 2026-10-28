# hermes.base.broker

The module is responsible for managing the lifecycle of all locally-hosted Nodes. 
It is also the program's entrypoint to the continuous sensing and processing.

[`broker_interface`](#hermes.base.broker.broker_interface) - base interface for Broker function.

[`broker`](#hermes.base.broker.broker) - concrete FSM-based Broker with distributed LAN connectivity.

[`broker_states`](#hermes.base.broker.broker_states) - FSM states of the Broker.

Startup has two distributed barriers. HELLO/ACK first synchronizes each host
with its configured data publishers and subscribers. After forwarding subscriptions
and sending local START preparation messages, each Broker waits for START? from
every local Node, then sends BROKER_READY to its peers. It continues forwarding
subscriptions and handling synchronization traffic while waiting for peer readiness.
Only after its own setup and all peer check-ins does the master choose and
distribute START_TIME. Each host sends GO to its local Nodes at that time.

The master must list every slave in its remote publisher or subscriber configuration,
with the corresponding relationship configured on the slave. A slave can also have
other data peers; it announces readiness only after synchronizing with all of them.
All hosts must run the same startup protocol version.

## ::: hermes.base.broker.broker_interface

## ::: hermes.base.broker.broker

## ::: hermes.base.broker.broker_states
