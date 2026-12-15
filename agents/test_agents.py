"""
Test the multi-agent architecture
"""
from orchestrator import OrchestratorAgent

def test_workflow():
    print("=" * 60)
    print("TESTING MULTI-AGENT WORKFLOW")
    print("=" * 60)
    
    orchestrator = OrchestratorAgent()
    
    # Test with a sample payment
    test_payment_id = 'pay_1000000000'
    
    print(f"\n🔄 Processing payment: {test_payment_id}")
    result = orchestrator.process_failed_payment(test_payment_id)
    
    print("\n📊 DIAGNOSIS:")
    for key, value in result['diagnosis'].items():
        print(f"  {key}: {value}")
    
    print("\n🧠 DECISION:")
    for key, value in result['decision'].items():
        print(f"  {key}: {value}")
    
    print("\n⚡ EXECUTION:")
    print(f"  Status: {result['execution']['status']}")
    
    print("\n📚 LEARNING:")
    print(f"  Status: {result['learning']['status']}")
    
    print("\n✅ Multi-agent workflow test complete!")

if __name__ == "__main__":
    test_workflow()