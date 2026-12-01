module

/-
Copyright (c) 2026 Tyler B. Hughes. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Tyler B. Hughes
-/

public import KPlayerWarSmallestCycleAndPeriod.Basic

/-!
# Place sequences: lengths, entries and the slot count

Basic facts about `placeSeq`, `placeLabels` and `labeledSlots`: seat `i`'s
place sequence has `k + (k - i) % k` entries, entry `u` is `(i + u) % k`, and
the total number of slots is the pentagonal number `k(3k-1)/2`.
-/

namespace KPlayerWarSmallestCycleAndPeriod

@[expose] public section

/-- The tail `(i, i+1, …, k-1)` of `range k` as a `range'`. -/
theorem pl_filter_range (k i : Nat) (hi : i ≤ k) :
    (List.range k).filter (fun j => decide (i ≤ j)) = List.range' i (k - i) := by
  induction k with
  | zero =>
    have : i = 0 := by omega
    subst this
    rfl
  | succ k ih =>
    rw [List.range_succ, List.filter_append]
    by_cases h : i = k + 1
    · subst h
      have h1 : (List.range k).filter (fun j => decide (k + 1 ≤ j)) = [] := by
        rw [List.filter_eq_nil_iff]
        intro a ha
        rw [List.mem_range] at ha
        simp only [decide_eq_true_eq]
        omega
      rw [h1]
      simp
    · rw [ih (by omega)]
      have h2 : k + 1 - i = (k - i) + 1 := by omega
      rw [h2, List.range'_concat]
      have h3 : i + 1 * (k - i) = k := by omega
      rw [h3]
      simp only [List.filter_cons, List.filter_nil]
      have h4 : decide (i ≤ k) = true := by simp only [decide_eq_true_eq]; omega
      rw [h4]
      rfl

theorem placeSeq_length (k i : Nat) (hi : i < k) :
    (placeSeq k i).length = k + (k - i) % k := by
  unfold placeSeq
  by_cases h : i = 0
  · subst h
    simp
  · simp only [h, ite_false]
    rw [List.length_append, pl_filter_range k i (by omega),
      List.length_range', List.length_range, Nat.mod_eq_of_lt (by omega)]
    omega

theorem placeSeq_length_lt (k i : Nat) (hk : 1 ≤ k) (hi : i < k) :
    k ≤ (placeSeq k i).length ∧ (placeSeq k i).length < 2 * k := by
  rw [placeSeq_length k i hi]
  have := Nat.mod_lt (k - i) (show k > 0 by omega)
  omega

theorem pl_placeSeq_zero (k : Nat) : placeSeq k 0 = List.range k := by
  simp [placeSeq]

theorem pl_placeSeq_pos (k i : Nat) (h : i ≠ 0) (hi : i ≤ k) :
    placeSeq k i = List.range' i (k - i) ++ List.range k := by
  unfold placeSeq
  simp only [h, ite_false]
  rw [pl_filter_range k i hi]

theorem placeSeq_getElem (k i u : Nat) (hi : i < k)
    (hu : u < (placeSeq k i).length) : (placeSeq k i)[u] = (i + u) % k := by
  by_cases h : i = 0
  · subst h
    simp only [pl_placeSeq_zero] at hu ⊢
    rw [List.getElem_range]
    rw [List.length_range] at hu
    rw [Nat.zero_add, Nat.mod_eq_of_lt hu]
  · simp only [pl_placeSeq_pos k i h (by omega)] at hu ⊢
    rw [List.length_append, List.length_range', List.length_range] at hu
    by_cases hu' : u < k - i
    · rw [List.getElem_append_left (by rw [List.length_range']; exact hu'),
        List.getElem_range']
      rw [Nat.mod_eq_of_lt (by omega)]
      omega
    · rw [List.getElem_append_right (by rw [List.length_range']; omega),
        List.getElem_range]
      simp only [List.length_range']
      have e : i + u = (u - (k - i)) + k := by omega
      rw [e, Nat.add_mod_right, Nat.mod_eq_of_lt (by omega)]

theorem placeLabels_length (k : Nat) : (placeLabels k).length = k := by
  simp [placeLabels]

theorem placeLabels_getElem (k i : Nat) (hi : i < (placeLabels k).length) :
    (placeLabels k)[i] = placeSeq k i := by
  simp [placeLabels]

/-- Membership in a zip, by index. -/
theorem pl_mem_zip_iff {α β : Type} (L : List α) (M : List β) (a : α) (b : β) :
    (a, b) ∈ L.zip M ↔
      ∃ u, ∃ h1 : u < L.length, ∃ h2 : u < M.length, L[u] = a ∧ M[u] = b := by
  rw [List.mem_iff_getElem]
  constructor
  · rintro ⟨u, hu, h⟩
    rw [List.length_zip] at hu
    rw [List.getElem_zip] at h
    injection h with h1 h2
    exact ⟨u, by omega, by omega, h1, h2⟩
  · rintro ⟨u, h1, h2, ha, hb⟩
    refine ⟨u, by rw [List.length_zip]; omega, ?_⟩
    rw [List.getElem_zip, ha, hb]

theorem mem_labeledSlots (k : Nat) (s : List (List Nat))
    (hlen : s.map List.length = (placeLabels k).map List.length) (c l : Nat) :
    (c, l) ∈ labeledSlots k s ↔
      ∃ i, ∃ hi : i < s.length, ∃ u, ∃ hu : u < s[i].length,
        s[i][u] = c ∧ (i + u) % k = l := by
  have hsl : s.length = k := by
    have := congrArg List.length hlen
    simpa [List.length_map, placeLabels_length] using this
  have hrow : ∀ i (hi : i < s.length),
      s[i].length = (placeSeq k i).length := by
    intro i hi
    have h1 : (s.map List.length)[i]'(by simp; exact hi) =
        ((placeLabels k).map List.length)[i]'(by
          simp [placeLabels_length]; omega) := by
      simp only [hlen]
    simpa [placeLabels] using h1
  unfold labeledSlots
  rw [List.mem_flatMap]
  constructor
  · rintro ⟨⟨p, q⟩, hpq, hm⟩
    rw [pl_mem_zip_iff] at hpq
    obtain ⟨i, h1, h2, hp, hq⟩ := hpq
    rw [pl_mem_zip_iff] at hm
    obtain ⟨u, h3, h4, hc, hl⟩ := hm
    subst hp hq
    simp only [placeLabels_getElem] at hl h4 h3 hc
    refine ⟨i, h1, u, h3, hc, ?_⟩
    rw [← hl, placeSeq_getElem k i u (by omega) h4]
  · rintro ⟨i, hi, u, hu, hc, hl⟩
    refine ⟨(s[i], (placeLabels k)[i]'(by rw [placeLabels_length]; omega)),
      ?_, ?_⟩
    · rw [pl_mem_zip_iff]
      exact ⟨i, hi, by rw [placeLabels_length]; omega, rfl, rfl⟩
    · rw [pl_mem_zip_iff]
      have hu' : u < (placeSeq k i).length := by rw [← hrow i hi]; exact hu
      refine ⟨u, hu, by simp only [placeLabels_getElem]; exact hu', hc, ?_⟩
      simp only [placeLabels_getElem]
      rw [placeSeq_getElem k i u (by omega) hu', hl]

/-- Seat lengths: `k` for seat 0 and `2k - i` for seat `i ≥ 1`. -/
theorem pl_len_succ (k m : Nat) (hm : m + 1 < k) :
    (placeSeq k (m + 1)).length = 2 * k - (m + 1) := by
  rw [placeSeq_length k (m + 1) hm, Nat.mod_eq_of_lt (by omega)]
  omega

theorem pl_len_zero (k : Nat) : (placeSeq k 0).length = k := by
  simp [placeSeq]

/-- `2 · Σ_{i ≤ m} len_i + m(m+1) = 2k + 4km` for `m < k`. -/
theorem pl_sum_aux (k m : Nat) (hm : m < k) :
    2 * ((List.range (m + 1)).map (fun i => (placeSeq k i).length)).sum
      + m * (m + 1) = 2 * k + 4 * k * m := by
  induction m with
  | zero => simp [pl_len_zero]
  | succ m ih =>
    rw [List.range_succ, List.map_append, List.sum_append]
    simp only [List.map_cons, List.map_nil, List.sum_cons, List.sum_nil]
    have ih' := ih (by omega)
    rw [pl_len_succ k m hm]
    grind

theorem placeLabels_flatten_length (k : Nat) :
    (placeLabels k).flatten.length = pentagonal k := by
  rw [List.length_flatten]
  unfold placeLabels pentagonal
  rw [List.map_map]
  cases k with
  | zero => rfl
  | succ m =>
    have h := pl_sum_aux (m + 1) m (by omega)
    have hf : (List.length ∘ placeSeq (m + 1)) =
        (fun i => (placeSeq (m + 1) i).length) := rfl
    rw [hf]
    generalize ((List.range (m + 1)).map
      (fun i => (placeSeq (m + 1) i).length)).sum = S at h ⊢
    have e : (m + 1) * (3 * (m + 1) - 1) = 2 * S := by grind
    rw [e]
    omega

end

end KPlayerWarSmallestCycleAndPeriod
