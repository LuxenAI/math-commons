import Lean
open Lean

def main : IO Unit := do
  initSearchPath (← findSysroot)
  let env ← importModules #[{module := `Proof}] {} (trustLevel := 0)
  let mut newConsts : Std.HashMap Name ConstantInfo := {}
  for m in #[`Statement, `Proof] do
    let some idx := env.getModuleIdx? m | throw (IO.userError s!"no module {m}")
    let md := env.header.moduleData[idx.toNat]!
    IO.println s!"module {m}: imports {md.imports.map (·.module)}; {md.constants.size} constants"
    for c in md.constants do
      newConsts := newConsts.insert c.name c
      let kind := match c with
        | .axiomInfo _ => "AXIOM" | .defnInfo d => s!"def({repr d.safety})" | .thmInfo _ => "thm"
        | .opaqueInfo _ => "OPAQUE" | .quotInfo _ => "QUOT" | .inductInfo _ => "induct"
        | .ctorInfo _ => "ctor" | .recInfo _ => "rec"
      if m == `Statement || !(`MCProof).isPrefixOf c.name then
        IO.println s!"  {c.name} : {kind}"
      if c.isUnsafe || c.isPartial then IO.println s!"  !! unsafe/partial {c.name}"
      match c with
      | .axiomInfo _ | .opaqueInfo _ | .quotInfo _ => IO.println s!"  !! suspicious kind {c.name}"
      | _ => pure ()
    -- names in MC namespace declared by Proof
    if m == `Proof then
      for c in md.constants do
        if (`MC).isPrefixOf c.name then IO.println s!"  !! Proof declares MC name {c.name}"
      let kinds := md.constants.foldl (init := (0,0,0)) fun (a,b,d) c =>
        match c with | .thmInfo _ => (a+1,b,d) | .defnInfo _ => (a,b+1,d) | _ => (a,b,d+1)
      IO.println s!"  Proof: theorems={kinds.1} defs={kinds.2.1} other={kinds.2.2}"
  let base ← importModules #[{module := `Init}] {} (trustLevel := 0)
  let _ ← base.replay newConsts
  IO.println s!"kernel replay of {newConsts.size} constants onto Init-only env: OK"
  -- confirm statement of MCProof.main matches MC.Claim syntactically
  let some ci := env.find? `MCProof.main | throw (IO.userError "no main")
  IO.println s!"MCProof.main type: {ci.type}"
  IO.println s!"type == const MC.Claim: {ci.type == mkConst `MC.Claim}"
