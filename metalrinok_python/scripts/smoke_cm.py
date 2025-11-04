#!/usr/bin/env python3
"""
Smoke test script for ML CM module
Tests database connection and CM calculation

Usage:
    python scripts/smoke_cm.py
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from ml_module.ml_service import build_cm_frame, predict_margin
    
    print("=" * 60)
    print("CM Module Smoke Test")
    print("=" * 60)
    
    print("\n1. Building CM frame from database...")
    df = build_cm_frame()
    print(f"   ✓ Loaded {len(df)} records")
    print(f"   Columns: {', '.join(df.columns)}")
    
    print("\n2. CM core head (first 5 rows):")
    print(df.head().to_string(index=False))
    
    print("\n3. Portfolio quarterly CM (last 4 quarters):")
    pf = predict_margin("portfolio_q")
    print(pf.tail(4).to_string(index=False))
    
    print("\n✅ Smoke test passed!")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("\nMake sure you have installed dependencies:")
    print("  pip install pandas openpyxl")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

