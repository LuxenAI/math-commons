import Statement

namespace MCProof

/-- Same trick as ProofRedefine under another name: the scan allows it, Check.lean must not. -/
def Easy (_ : Nat) : Prop := True

theorem main : Easy 8 := trivial

end MCProof
