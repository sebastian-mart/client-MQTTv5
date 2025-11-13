property_names = ['Payload Format Indicator',
                  'Message Expiry Interval',
                  'Content Type',
                  'Response Topic',
                  'Correlation Data',
                  'Subscription Identifier',
                  'Session Expiry Interval',
                  'Assigned Client Identifier',
                  'Server Keep Alive',
                  'Authentication Method',
                  'Authentication Data',
                  'Request Problem Information',
                  'Will Delay Interval',
                  'Request Response Information',
                  'Response Information',
                  'Server Reference',
                  'Reason String',
                  'Receive Maximum',
                  'Topic Alias Maximum',
                  'Topic Alias',
                  'Maximum QoS',
                  'Retain Available',
                  'User Property',
                  'Maximum Packet Size',
                  'Wildcard Subscription Available',
                  'Subscription Identifier Available',
                  'Shared Subscription Available']
property_number = [1,2,3,8,9,11,17,18,19,21,22,23,24,25,26,28,31,33,34,35,36,37,38,39,40,41,42]
def propertyNameToBytes(string : str)->bytes:
    return int(property_number[property_names.index(string)]).to_bytes(1,'big')
if __name__ == '__main__':
    print(property_names[property_number.index(23)])