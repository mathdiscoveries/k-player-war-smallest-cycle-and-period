module

/-
Copyright (c) 2026 Tyler B. Hughes. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Tyler B. Hughes
-/

public import KPlayerWarSmallestCycleAndPeriod.Core

/-!
# Small results (`Small.lean`)

The upper-half lcm identity of Proposition 6 and the three-player and
k-player five-card examples of Propositions 12 and 13 (the latter with two
active players at every turn).
Pure core Lean 4.35; helper lemmas other than the exported lcm lemmas carry
the prefix `sm_`.
-/

namespace KPlayerWarSmallestCycleAndPeriod

@[expose] public section

/-! ## lcm of a list -/

theorem sm_foldl_lcm_dvd_iff_aux (l : List Nat) (a L : Nat) :
    l.foldl Nat.lcm a ∣ L ↔ a ∣ L ∧ ∀ x ∈ l, x ∣ L := by
  induction l generalizing a with
  | nil => simp
  | cons x l ih =>
    simp only [List.foldl_cons, ih, Nat.lcm_dvd_iff, List.mem_cons,
      forall_eq_or_imp]
    constructor
    · intro ⟨⟨h1, h2⟩, h3⟩; exact ⟨h1, h2, h3⟩
    · intro ⟨h1, h2, h3⟩; exact ⟨⟨h1, h2⟩, h3⟩

theorem foldl_lcm_dvd_iff (l : List Nat) (L : Nat) :
    l.foldl Nat.lcm 1 ∣ L ↔ ∀ x ∈ l, x ∣ L := by
  rw [sm_foldl_lcm_dvd_iff_aux]
  simp

theorem sm_foldl_lcm_pos (l : List Nat) (a : Nat) (ha : 0 < a)
    (hl : ∀ x ∈ l, 0 < x) : 0 < l.foldl Nat.lcm a := by
  induction l generalizing a with
  | nil => simpa using ha
  | cons x l ih =>
    simp only [List.foldl_cons]
    apply ih
    · exact Nat.lcm_pos ha (hl x (by simp))
    · intro y hy; exact hl y (by simp [hy])

theorem lcmUpTo_pos (m : Nat) : 0 < lcmUpTo m := by
  unfold lcmUpTo
  apply sm_foldl_lcm_pos _ 1 (by decide)
  intro x hx
  rw [List.mem_range'_1] at hx
  omega

/-- Every `d` in `1, …, 2k-1` divides some element of `k, …, 2k-1`. -/
theorem sm_dvd_upper (k d : Nat) (h1 : 1 ≤ d) (h2 : d ≤ 2 * k - 1) :
    ∃ j, j < k ∧ d ∣ k + j := by
  by_cases hdk : k ≤ d
  · exact ⟨d - k, by omega, ⟨1, by omega⟩⟩
  · have hm := Nat.div_add_mod k d
    have hr := Nat.mod_lt k (show d > 0 by omega)
    by_cases h0 : k % d = 0
    · exact ⟨0, by omega, ⟨k / d, by omega⟩⟩
    · refine ⟨d * (k / d + 1) - k, ?_, ⟨k / d + 1, ?_⟩⟩
      · rw [Nat.mul_succ]; omega
      · rw [Nat.mul_succ] at *; omega

theorem lcmUpTo_dvd_iff (k L : Nat) (hk : 2 ≤ k) :
    lcmUpTo (2 * k - 1) ∣ L ↔ ∀ j, j < k → (k + j) ∣ L := by
  unfold lcmUpTo
  rw [foldl_lcm_dvd_iff]
  constructor
  · intro h j hj
    apply h
    rw [List.mem_range'_1]
    omega
  · intro h x hx
    rw [List.mem_range'_1] at hx
    obtain ⟨j, hj, hd⟩ := sm_dvd_upper k x (by omega) (by omega)
    exact Nat.dvd_trans hd (h j hj)

theorem lcm_upTo_eq_lcm_upper_half (k : Nat) (hk : 2 ≤ k) :
    lcmUpTo (2 * k - 1) = (List.range' k k).foldl Nat.lcm 1 := by
  apply Nat.dvd_antisymm
  · rw [lcmUpTo_dvd_iff k _ hk]
    intro j hj
    have := (foldl_lcm_dvd_iff (List.range' k k) _).1 (Nat.dvd_refl _)
    apply this
    rw [List.mem_range'_1]
    omega
  · rw [foldl_lcm_dvd_iff]
    intro x hx
    rw [List.mem_range'_1] at hx
    have := (lcmUpTo_dvd_iff k _ hk).1 (Nat.dvd_refl _)
    have h2 := this (x - k) (by omega)
    rwa [show k + (x - k) = x by omega] at h2

/-! ## Exposed descending sort equation (for Lean 4.35 `module` mode) -/

def sm_insDesc (x : Nat) : List Nat → List Nat
  | [] => [x]
  | y :: ys => if y ≤ x then x :: y :: ys else y :: sm_insDesc x ys

def sm_sortDesc : List Nat → List Nat
  | [] => []
  | x :: xs => sm_insDesc x (sm_sortDesc xs)

theorem sm_insDesc_perm (x : Nat) (l : List Nat) : List.Perm (sm_insDesc x l) (x :: l) := by
  induction l with
  | nil => exact List.Perm.refl _
  | cons y ys ih =>
    simp only [sm_insDesc]
    split
    · exact List.Perm.refl _
    · exact (List.Perm.cons y ih).trans (List.Perm.swap x y ys)

theorem sm_sortDesc_perm (l : List Nat) : List.Perm (sm_sortDesc l) l := by
  induction l with
  | nil => exact List.Perm.refl _
  | cons x xs ih => exact (sm_insDesc_perm x _).trans (List.Perm.cons x ih)

theorem sm_mem_insDesc {x a : Nat} {l : List Nat} : a ∈ sm_insDesc x l ↔ a = x ∨ a ∈ l := by
  rw [(sm_insDesc_perm x l).mem_iff, List.mem_cons]

theorem sm_insDesc_pairwise (x : Nat) {l : List Nat} (hl : l.Pairwise (fun a b => b ≤ a)) :
    (sm_insDesc x l).Pairwise (fun a b => b ≤ a) := by
  induction l with
  | nil => simp [sm_insDesc]
  | cons y ys ih =>
    simp only [sm_insDesc]
    have ⟨hy, hys⟩ := List.pairwise_cons.mp hl
    split
    · refine List.pairwise_cons.mpr ⟨?_, hl⟩
      intro z hz
      rcases List.mem_cons.mp hz with rfl | hz
      · assumption
      · exact Nat.le_trans (hy z hz) (by assumption)
    · refine List.pairwise_cons.mpr ⟨?_, ih hys⟩
      intro z hz
      rcases sm_mem_insDesc.mp hz with rfl | hz
      · omega
      · exact hy z hz

theorem sm_sortDesc_pairwise (l : List Nat) : (sm_sortDesc l).Pairwise (fun a b => b ≤ a) := by
  induction l with
  | nil => simp [sm_sortDesc]
  | cons x xs ih => exact sm_insDesc_pairwise x ih

theorem sm_eq_of_perm_ge : ∀ {l₁ l₂ : List Nat},
    List.Perm l₁ l₂ →
    l₁.Pairwise (fun a b => b ≤ a) →
    l₂.Pairwise (fun a b => b ≤ a) →
    l₁ = l₂
  | [], [], _, _, _ => rfl
  | [], _ :: _, hp, _, _ => absurd hp.length_eq (by simp)
  | _ :: _, [], hp, _, _ => absurd hp.length_eq (by simp)
  | a :: as, b :: bs, hp, h1, h2 => by
    have ⟨ha, has⟩ := List.pairwise_cons.mp h1
    have ⟨hb, hbs⟩ := List.pairwise_cons.mp h2
    have hab : a = b := by
      have ha_in : a ∈ b :: bs := hp.subset (by simp)
      have hb_in : b ∈ a :: as := hp.symm.subset (by simp)
      rcases List.mem_cons.mp ha_in with rfl | ha_bs
      · rfl
      · rcases List.mem_cons.mp hb_in with hba | hb_as
        · exact hba.symm
        · have := hb a ha_bs
          have := ha b hb_as
          omega
    subst hab
    exact congrArg (a :: ·) (sm_eq_of_perm_ge (hp.cons_inv) has hbs)

theorem sm_mergeSort_desc_eq_sortDesc (l : List Nat) :
    l.mergeSort (fun a b => decide (b ≤ a)) = sm_sortDesc l := by
  apply sm_eq_of_perm_ge
  · exact (List.mergeSort_perm l _).trans (sm_sortDesc_perm l).symm
  · have h := List.pairwise_mergeSort (le := fun a b => decide (b ≤ a))
      (by intro a b c hab hbc; simp only [decide_eq_true_eq] at *; omega)
      (by intro a b; by_cases h : b ≤ a <;> simp [h] <;> omega) l
    exact h.imp (by intro a b hab; exact of_decide_eq_true hab)
  · exact sm_sortDesc_pairwise l

/-! ## The three-player five-card example -/

theorem sm_r2_after_three :
    warIter 3 [[1], [2, 3, 4], [5]] = [[], [4, 2], [1, 5, 3]] := by
  simp +decide [warIter, warStep, trickOf, shownCards, topCard, sm_mergeSort_desc_eq_sortDesc, sm_sortDesc, sm_insDesc, List.filterMap]

theorem three_player_five_card_example :
    AllActive [[1], [2, 3, 4], [5]] ∧
    warIter 1 [[1], [2, 3, 4], [5]] = [[], [3, 4], [5, 2, 1]] ∧
    warIter 3 [[1], [2, 3, 4], [5]] = [[], [4, 2], [1, 5, 3]] ∧
    warIter 6 [[], [4, 2], [1, 5, 3]] = [[], [4, 2], [1, 5, 3]] ∧
    (∀ p : Nat, 0 < p → p < 6 →
      warIter p [[], [4, 2], [1, 5, 3]] ≠ [[], [4, 2], [1, 5, 3]]) := by
  refine ⟨?_, ?_, sm_r2_after_three, ?_, ?_⟩
  · unfold AllActive; decide
  · simp +decide [warIter, warStep, trickOf, shownCards, topCard,
      sm_mergeSort_desc_eq_sortDesc, sm_sortDesc, sm_insDesc, List.filterMap]
  · simp +decide [warIter, warStep, trickOf, shownCards, topCard,
      List.filterMap]
  · intro p hp hp6
    obtain rfl | rfl | rfl | rfl | rfl : p = 1 ∨ p = 2 ∨ p = 3 ∨ p = 4 ∨ p = 5 :=
      by omega
    all_goals simp +decide [warIter, warStep, trickOf, shownCards, topCard,
      List.filterMap]

/-! ## Empty piles in front commute with the game -/

theorem sm_warStep_nil_cons (s : List (List Nat)) :
    warStep ([] :: s) = [] :: warStep s := by
  have h1 : shownCards ([] :: s) = shownCards s := rfl
  have h2 : topCard ([] :: s) = topCard s := by
    simp [topCard, h1]
  have h3 : trickOf ([] :: s) = trickOf s := by
    simp [trickOf, h1]
  unfold warStep
  rw [h1, h2, h3]
  split <;> simp

theorem sm_warIter_nil_cons (t : Nat) (s : List (List Nat)) :
    warIter t ([] :: s) = [] :: warIter t s := by
  induction t generalizing s with
  | zero => rfl
  | succ t ih => simp only [warIter, sm_warStep_nil_cons, ih]

theorem sm_warIter_replicate_nil (m t : Nat) (s : List (List Nat)) :
    warIter t (List.replicate m [] ++ s) = List.replicate m [] ++ warIter t s := by
  induction m with
  | zero => rfl
  | succ m ih =>
    simp only [List.replicate_succ, List.cons_append, sm_warIter_nil_cons, ih]

theorem sm_r2_period_six : warIter 6 [[5, 3], [2, 4, 1]] = [[5, 3], [2, 4, 1]] := by
  simp +decide [warIter, warStep, trickOf, shownCards, topCard,
    List.filterMap]

theorem sm_shownCards_replicate_nil (m : Nat) (s : List (List Nat)) :
    shownCards (List.replicate m [] ++ s) = shownCards s := by
  induction m with
  | zero => rfl
  | succ m ih =>
    rw [List.replicate_succ, List.cons_append]
    exact ih

/-- The two-player 5-card cycle keeps both players active at every turn. -/
theorem sm_r2_two_active (t : Nat) :
    (shownCards (warIter t [[5, 3], [2, 4, 1]])).length = 2 := by
  have hper : warIter t [[5, 3], [2, 4, 1]] = warIter (t % 6) [[5, 3], [2, 4, 1]] := by
    have h := warIter_periodic 6 (t % 6) (t / 6) [[5, 3], [2, 4, 1]] sm_r2_period_six
    rw [Nat.mod_add_div] at h
    exact h
  rw [hper]
  have ht : t % 6 < 6 := Nat.mod_lt t (by decide)
  generalize t % 6 = r at ht ⊢
  obtain rfl | rfl | rfl | rfl | rfl | rfl :
      r = 0 ∨ r = 1 ∨ r = 2 ∨ r = 3 ∨ r = 4 ∨ r = 5 := by omega
  all_goals simp +decide [warIter, warStep, trickOf, shownCards, topCard,
    sm_mergeSort_desc_eq_sortDesc, sm_sortDesc, sm_insDesc, List.filterMap]

theorem five_card_cycle_without_all_active (k : Nat) (hk : 3 ≤ k) :
    ∃ s : List (List Nat), IsWarState k 5 s ∧
      s.countP (fun q => q.isEmpty) = k - 2 ∧
      (∀ t : Nat, (shownCards (warIter t s)).length = 2) ∧
      warIter 6 s = s ∧
      (∀ p : Nat, 0 < p → p < 6 → warIter p s ≠ s) := by
  refine ⟨List.replicate (k - 2) [] ++ [[5, 3], [2, 4, 1]], ⟨?_, ?_⟩, ?_, ?_, ?_, ?_⟩
  · simp; omega
  · simp only [List.flatten_append, List.flatten_replicate_nil, List.nil_append]
    decide
  · simp [List.countP_append, List.countP_replicate]
  · intro t
    rw [sm_warIter_replicate_nil, sm_shownCards_replicate_nil]
    exact sm_r2_two_active t
  · rw [sm_warIter_replicate_nil, sm_r2_period_six]
  · intro p hp1 hp2 heq
    rw [sm_warIter_replicate_nil] at heq
    have h2 : warIter p [[5, 3], [2, 4, 1]] = [[5, 3], [2, 4, 1]] :=
      List.append_cancel_left heq
    obtain rfl | rfl | rfl | rfl | rfl : p = 1 ∨ p = 2 ∨ p = 3 ∨ p = 4 ∨ p = 5 := by omega
    all_goals exact (by
      simp +decide [warIter, warStep, trickOf, shownCards, topCard,
        sm_mergeSort_desc_eq_sortDesc, sm_sortDesc, sm_insDesc, List.filterMap] :
      warIter _ [[5, 3], [2, 4, 1]] ≠ [[5, 3], [2, 4, 1]]) h2

end

end KPlayerWarSmallestCycleAndPeriod
