"""Make a self-contained replay kit for the ordered core bounds."""
from hashlib import sha256
import os
from pathlib import Path
from subprocess import check_output
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
FILES = """
NATIVE_MAX_SAVING.md NATIVE_SAVING_BOUNDS.md native_saving_bounds.py native_saving_cut.py native_saving_states.py
native_max_saving_states.txt native_max_saving.py native_max_saving.cpp native_max_saving_audit.py native_max_saving_audit.cpp
native_grid_saving.py native_saving_atlas.py test_native_saving_atlas.py out/native-savings.html
out/native-max-saving.zip out/native-max-saving.csv out/native-grid-saving.zip out/native-grid-saving.csv
NATIVE_STRICT_LEVELS.md native_strict_levels.py native_strict_levels.cpp native_strict_levels_audit.py
out/native-strict-levels.txt out/native-strict-levels.csv out/native-strict-levels.zip
NATIVE_STRICT_FOUR86.md native_strict_four86.py out/native-strict-four86.txt
NATIVE_SAVING_PERIOD.md native_saving_period.py native_saving_period_audit.py test_native_saving_period.py
out/native-saving-period.csv out/native-saving-period.zip
NATIVE_TIE_DISCOUNT.md native_tie_discount.py native_tie_discount.txt native_tie_bias.txt test_native_tie_discount.py
NATIVE_KANJI_CREDIT.md native_kanji_credit.py native_kanji_credit.txt native_kanji_bias.txt test_native_kanji_credit.py
NATIVE_FRONTIER_FORMULA.md native_frontier_formula.py
NATIVE_SUM_GLOBAL.md native_sum_global.cpp native_sum_global.py native_sum_global.txt
NATIVE_STRICT_SUM.md native_strict_sum.py native_strict_sum.cpp out/native-strict-sum.zip out/native-strict-sum.csv
NATIVE_STRICT_DEEPER.md native_strict_deeper.py native_strict_deeper.cpp native_strict_prices.cpp
native_strict_deeper_examples.txt test_native_strict_deeper.py out/native-strict-deeper.zip out/native-strict-deeper.txt
out/native-strict-deeper-two.txt out/native-strict-deeper.csv out/native-strict-deeper-grid.csv
NATIVE_GAIN.md native_gain.py native_gain_weights.txt native_gain_witness.txt test_native_gain.py
NATIVE_STRICT_TEN.md native_strict_ten.py native_strict_ten.cpp test_native_strict_ten.py
out/native-strict-ten.txt out/native-strict-ten.csv
NATIVE_DEFICIT.md native_deficit.py test_native_deficit.py
NATIVE_FRONTIER_COUNTS.md native_frontier_counts.py native_frontier_counts_audit.py
test_native_frontier_counts_audit.py out/native-frontier-bounds.csv
QR_BRIEF.md NATIVE_FRONTIER.md native_frontier.py native_frontier_audit.py
native_frontier_atlas.py test_native_frontier.py test_native_frontier_atlas.py
out/native-frontier.csv out/native-frontier.zip out/native-frontier.html
NATIVE_OPEN_LENGTH.md native_length_search.hpp native_length_states.txt native_length_cut.py
native_open_length.cpp native_open_length.py native_open_length_audit.cpp native_open_length_audit.py
test_native_open_length.py out/native-open-length.zip out/native-open-length.csv out/native-open-lengths.html
NATIVE_STRICT_ENDPOINTS.md native_strict_endpoints.py test_native_strict_endpoints.py
NATIVE_STRICT_REPEATS.md native_strict_repeats.cpp native_strict_repeats.py test_native_strict_repeats.py
out/native-strict-repeats.zip out/native-strict-repeats.csv
NATIVE_TIES.md native_ties.py native_ties_audit.py test_native_ties.py out/native-ties.zip out/native-ties.csv
NATIVE_TRANSFER_COUNTS.md native_transfer_counts.py test_native_transfer_counts.py
NATIVE_STRICT_LENGTH.md native_strict_length.cpp native_strict_length.py test_native_strict_length.py
out/native-strict-length.csv out/native-strict-length.zip
native_length_atlas.py test_native_length_atlas.py out/native-lengths.html
NATIVE_STRICT_MOVE.md native_strict_move.py native_strict_move.hpp native_strict_move_audit.py
native_strict_move.txt native_strict_markers.txt
NATIVE_STRICT_FIVE.md native_strict_five.py native_strict_five.txt test_native_strict_five.py
out/native-strict-five.zip NATIVE_STRICT_NEARBY.md native_strict_nearby.py native_strict_anchors.txt
NATIVE_WINNERS.md native_winners.py native_winners_audit.py native_winners_readers.py
test_native_winners.py out/native-winners.csv out/native-winners.zip native_flag_wide.txt
NATIVE_ABSOLUTE.md native_absolute.py test_native_absolute.py native_absolute_states.txt
NATIVE_ABSOLUTE_BIAS.md native_absolute_weights.txt native_absolute_small.txt
NATIVE_RUN_FLOOR.md native_run_floor.py native_run_floor.cpp test_native_run_floor.py
NATIVE_TRANSFER.md native_transfer.py native_transfer_runs.py test_native_transfer.py
NATIVE_RECORDS.md native_records.py test_native_records.py out/native-records.csv
NATIVE_SPEED.md native_speed.py test_native_speed.py
NATIVE_BIAS.md native_bias.py native_bias.txt native_bias_wide.txt native_bias_audit.py native_units_audit.py
NATIVE_COVER.md native_cover.py native_cover.txt native_cover_audit.py
NATIVE_SCORE.md native_score.py test_native_score.py
NATIVE_FLAG.md native_flag.py native_flag.txt native_flag_middle.txt native_flag_audit.py
NATIVE_BANDS.md native_bands.py native_bands_audit.py native_bias_middle.txt
NATIVE_CARRY.md native_carry.py native_carry.cpp native_carry_audit.py test_native_carry.py
native_carry_weights.txt native_carry_middle.txt native_carry_wide.txt
NATIVE_CUT.md native_cut.py native_cut.cpp
NATIVE_CUT_FOUR.md native_cut_four.py native_cut_four.cpp native_packing.cpp test_native_four_prices.py
NATIVE_MIDDLE_FOUR.md native_middle_four.py
NATIVE_WIDE.md native_wide.py
NATIVE_FAST.md native_fast.py test_native_fast.py
NATIVE_NARROW.md native_narrow.py native_carry_00.txt native_carry_10.txt native_carry_20.txt
NATIVE_EXAMPLES.md native_examples.py out/native-examples.zip
NATIVE_MIDDLE.md native_middle.py native_middle_prior.py native_atlas.py out/native-prices.csv out/native-prices.html
NATIVE_RESIDUE.md native_residue.py native_residue_prior.py
NATIVE_STRICT_GRID.md native_strict_grid.py test_native_strict_grid.py out/native-strict-grid.csv
NATIVE_STRICT_PEAK.md native_strict_peak.py native_strict_peak.cpp test_native_strict_peak.py
out/native-strict-peak.csv out/native-strict-peak.zip native_strict_readers.py
native_strict_atlas.py test_native_strict_atlas.py out/native-strict-prices.csv out/native-strict-prices.html
NATIVE_STRICT.md native_strict.py native_strict.cpp native_strict_weights.txt
NATIVE_CONTEXT.md native_context.py native_context_audit.py native_context_weights.txt test_native_context.py
NATIVE_BOUNDARY.md native_boundary.py native_context_prior.py
NATIVE_COSTCUTS.md native_costcuts.py native_costcuts.cpp
NATIVE_RUN_GRID.md native_run_grid.py
NATIVE_FIVE.md native_five.py native_five.txt
NATIVE_FIVE_MIDDLE.md native_five_middle.py native_five_middle.txt
NATIVE_CAPS.md native_caps.py test_native_caps.py
NATIVE_CLOSE.md native_close.py native_odd.py native_odd.txt
NATIVE_FIVE_MIN.md native_five_min.cpp native_five_min.py
NATIVE_PARITY.md native_parity.py native_parity.txt
NATIVE_QUEUE_BOUND.md native_queue_bound.py native_queue_weights.txt native_queue_audit.py
NATIVE_RUNS.md native_runs.py
NATIVE_MINIMUM.md native_minimum.cpp native_minimum.py
NATIVE_TUNED.md native_tuned.py native_tuned.txt native_tuned_prior.py
NATIVE_FOUR.md native_four.py test_native_four.py
NATIVE_FOUR_SHORT.md native_four_short.cpp native_four_short.py NATIVE_FOUR83.md native_four83.py
NATIVE_EVEN.md native_even.py native_period_36.txt NATIVE_LIFT.md native_lift.py native_lift.txt
NATIVE_UNBOUNDED.md native_unbounded.py
NATIVE_WINDOWS.md native_windows.cpp native_windows.py
NATIVE_SHORT.md native_short.cpp native_short.py test_native_short.py
native_short_L.txt native_short_M.txt native_short_Q.txt native_short_H.txt
native_tail_L.txt native_tail_M.txt native_tail_Q.txt native_tail_H.txt
NATIVE_PERIOD.md native_period.py native_period_18.txt native_period_78.txt
NATIVE_THREE.md native_three.py native_three.cpp
NATIVE_DOT.md native_dot.py native_dot.txt NATIVE_LIMIT.md native_limit.cpp native_limit.py native_limit85.txt native_limit89.txt
NATIVE_PEAK.md native_peak.cpp native_peak.py native_peak_verify.py core_native_peak_frame.txt test_native_peak.py
CORE_NATIVE_SHIFT.md core_native_shift.py core_native_shift.cpp core_native_shift.txt parallel_full.py
NATIVE_EXACT.md native_exact.py native_exact_check.py core_native_mark.txt
NATIVE_CYCLE.md native_cycle.py
HANZI.md hanzi.py hanzi_bound.py test_hanzi.py hanzi_prior.py hanzi_readers.py
NATIVE_PAIR.md native_pair.py native_bound.py native_readers.py test_native_pair.py
CORE_AUTO_ALIGN.md core_auto_align.py CORE_NATIVE_ALIGN.md core_native_align.py
CORE_NATIVE_ASCII.md core_native_ascii.py CORE_SHARED_RATE.md core_shared_rate.py
CORE_WORD_BOUNDS.md core_word_bounds.py core_word_bounds.cpp core_word_examples.py core_word_plans.txt
CORE_NATIVE.md core_native.py
CORE_CYCLE.md core_cycle.py core_cycle_seed.txt core_cycle_bound.py core_cycle_prior.py
CORE_SUFFIX.md core_suffix.py core_suffix.txt
CORE_EURO_SHORT.md core_euro_short.py core_euro_fits.tsv core_template83.txt
CORE_IMPLICIT.md core_euro_all.py core_implicit.py core_guess.js test_core_implicit.py
CORE_SPINE.md core_spine.py
CORE_SPINE_TWO.md core_spine_two.py core_template79.txt
CORE_SPINE_BYTES.md core_spine_bytes.py core_euro.py core_template_euro.txt test_core_euro.py
EXTRA_WORDS.md extra_words.py extra_words.txt extra_79.txt extra_words_check.py test_extra_words.py
CORE_BYTE_JOIN.md core_byte_join.py test_core_byte_join.py
CORE_FOUR.md core_four.py core_four.cpp core_four.txt
CORE_FOUR_PRICE.md core_four_price.py core_four_price.cpp
CORE_FOUR_ALL.md core_four_all.py core_template4.txt test_core_four.py
CORE_FOUR_CURVE.md core_four_curve.py core_four_fits.py core_template86.txt
CORE_TRIPLE_SHORT.md core_triple_short.py core_template78.txt
CORE_TRIPLE_151.md core_triple_151.py CORE_TRIPLE_ALL.md core_triple_all.py
CORE_TRIPLE_BYTES.md core_triple_bytes.py core_triple_bytes.cpp
CORE_TRIPLE_CAPS.md core_triple_caps.py
CORE_THREE_RAW.md core_three_raw.py test_core_triple.py core_template84.txt
CORE_TRIPLE_WEIGHT.md core_triple_weight.py core_triple_weight.cpp
CORE_TRIPLE_FILL.md core_triple_fill.py core_triple_gallery.py out/qr-comparison.html
CORE_TRIPLE_CURVE.md core_triple_curve.py core_triple_curve.cpp core_three_84.txt
CORE_TRIPLE_PRICE.md core_triple_price.py core_triple_price.cpp
CORE_TRIPLE_LENGTH.md core_triple_length.py core_triple_length.cpp core_triple_length.txt
CORE_THREE.md core_three.cpp core_three.py core_three_middle.py core_three_outer.py core_three_example.py core_three_fill.txt core_three_low.txt
CORE_DOUBLE.md core_double.py test_core_double.py CORE_SCALE.md core_scale.py
CORE_PEAK.md core_peak.py CORE_JAVA.md CorePrefix.java core_java.py reader_prior.py ReaderCheck.java
CORE_FAMILY.md core_family.py core_encode.py core_template.txt test_core_encode.py
parallel_reverse.py parallel_reverse.js parallel_word.py
CORE_BITS.md core_bits.py core_bits.cpp
CORE_RATES.md core_rates.py CORE_LENGTHS.md core_lengths.py PRIOR.md CORE_ORDER.md CORE_BYTES.md CORE.md BLOCK_FLOOR.md QUEUE_FLOOR.md JOINT_FLOOR.md
core_gap.txt core_gap.py core_order.py core_bytes.py core_floor.py
queue_cost.py block_floor.py joint_floor.py joint_floor.js orbit.py cuts.py
emit.py optimize.py paired.py prefixed.py projection.py mappings.py
length_bound.py free_floor.py source_eci.py guess.py js_floor.js
package.json package-lock.json requirements.txt read.js PROJECTION.md
""".split()


# Each key names the expected replay log. Each value is a script and its arguments.
NATIVE_CHECKS = {
    'native-speed':'native_speed',
    'native-score':'native_score',
    'native-bias-audit':'native_bias_audit',
    'native-units-audit':'native_units_audit',
    'native-cover-audit':'native_cover_audit',
    'native-cover':'native_cover --target 4799 --left 435',
    'native-cover-wide':'native_cover --wide --target 26446 --left 445',
    'native-bands-audit':'native_bands_audit',
    'native-bands':'native_bands --target 42140 --left 445',
    'native-flag-audit':'native_flag_audit',
    'native-flag':'native_flag 5710 476',
    'native-flag-middle':'native_flag --both 49235 475',
    'native-bias-wide':'native_bias --wide --target 39190 --left 636',
    'native-bias':'native_bias --target 7055 --left 616 --joins',
    'native-run-floor':'native_run_floor',
    'native-transfer':'native_transfer',
    'native-transfer-runs':'native_transfer_runs',
    'native-coverage':'native_flag 7301 623',
    'native-absolute-small':'native_absolute --small',
    'native-absolute':'native_absolute',
    'native-flag-wide':'native_flag --wide 32157 495',
    'native-coverage-bands':'native_flag --both 63663 646',
    'native-coverage-wide':'native_flag --wide 42113 672',
    'native-coverage-prices':'native_flag 7482 638',
    'native-records':'native_records',
    'native-winners':'native_winners',
    'native-winners-audit':'native_winners_audit',
    'native-strict-five':'native_strict_five',
    'native-strict-nearby':'native_strict_nearby',
    'native-strict-grid-cuts':'native_strict_grid --cuts',
    'native-strict-move-small':'native_strict_move 4650 7900',
    'native-strict-move-audit':'native_strict_move_audit',
    'native-strict-move':'native_strict_move 6950 10830',
    'native-transfer-counts':'native_transfer_counts',
    'native-transfer-gain':'native_transfer_counts --gain 2074',
    'native-ties':'native_ties',
    'native-ties-audit':'native_ties_audit',
    'native-strict-grid':'native_strict_grid',
    'native-strict-peak':'native_strict_peak',
    'native-strict-length':'native_strict_length',
    'native-strict-repeats':'native_strict_repeats',
    'native-strict-endpoints':'native_strict_endpoints',
    'native-length-cut-small':'native_length_cut --pilot',
    'native-length-cut':'native_length_cut',
    'native-open-length':'native_open_length',
    'native-open-length-audit':'native_open_length_audit',
    'native-open-length-atlas':'native_length_atlas --extended',
    'native-strict-deeper-quick':'native_strict_deeper --replay',
    'native-saving-bounds':'native_saving_bounds',
    'native-saving-cut-pilot':'native_saving_cut 5710 476',
    'native-max-saving-audit':'native_max_saving_audit',
    'native-max-saving-audit-expanded':'native_max_saving_audit --expanded',
    'native-max-saving':'native_max_saving',
    'native-grid-saving':'native_grid_saving',
    'native-saving-atlas':'native_saving_atlas',
    'native-strict-levels-quick':'native_strict_levels --replay',
    'native-strict-levels-audit':'native_strict_levels_audit',
    'native-strict-four86-quick':'native_strict_four86 --replay',
    'native-saving-period':'native_saving_period',
    'native-saving-period-audit':'native_saving_period_audit',
    'native-strict-sum-quick':'native_strict_sum --lead 3',
    'native-kanji-credit':'native_kanji_credit 539 934',
    'native-frontier-formula':'native_frontier_formula',
    'native-tie-discount-pilot':'native_tie_discount 405 560',
    'native-gain-pilot':'native_gain 1455 550',
    'native-strict-ten-quick':'native_strict_ten --replay',
    'native-deficit':'native_deficit',
    'native-frontier-counts':'native_frontier_counts',
    'native-frontier-baseline':'native_frontier_counts --gain 0',
    'native-frontier-counts-audit':'native_frontier_counts_audit',
    'native-frontier':'native_frontier --search-only',
    'native-frontier-audit':'native_frontier_audit',
    'native-frontier-atlas':'native_frontier_atlas',
    'native-length-atlas':'native_length_atlas',
    'native-strict-atlas':'native_strict_atlas',
}


def replay_native(work,env,z,*,skip=()):
    for label,command in NATIVE_CHECKS.items():
        if label in skip:
            continue
        name,*args = command.split()
        log = check_output([sys.executable,'-B',name+'.py',*args],cwd=work,env=env)
        assert log==z.read(f'out/replay-{label}.txt'),label


def pack(target):
    files = [ROOT/name for name in FILES]
    for folder in ('native-strict-five','native-absolute','native-score','native-fast','native-middle','native-cut','native-residue','native-boundary','native-automatic','native-five','native-five-middle','native-odd','native-minimum','native-tuned','native-tuned-short','native-even','native-four-short','native-short','native-period','native-peak','native-limit','native-dot','core-native-shift','native-exact','native-cycle','hanzi','native-pair','core','core-gap','core-rates','core-lengths','core-family','core-bits','core-peak','core-scale','core-double','core-three','core-triple-length','core-triple-price','core-triple-curve','core-triple-fill','core-three-raw','core-triple-weight','core-triple-all','core-triple-151','core-triple-short','core-triple-caps','core-native','core-cycle','core-suffix','core-implicit','core-euro-short','core-word-examples','core-spine','core-spine-two','extra-words','core-byte-join','core-euro','core-four','core-four-price','core-four-all','core-four-curve','core-four-fits'):
        files.extend(sorted((ROOT/'out'/folder).glob('*')))
    for name in (*NATIVE_CHECKS,'native-saving-states','native-max-saving-readers','native-grid-saving-readers','native-strict-levels','native-strict-levels-readers','native-strict-four86','native-saving-period-readers','native-sum-global','native-tie-discount','native-strict-deeper','native-strict-deeper-readers','native-strict-sum','native-strict-sum-readers','native-gain','native-flag-ties','native-strict-ten','native-frontier-readers','native-open-length-readers','native-strict-length-readers','native-ties-readers','native-strict-five-readers','native-winners-readers','native-strict-readers','native-examples','native-wide','native-cut-four','native-middle-four','native-narrow','native-fast','native-middle','native-middle-prior','native-atlas','native-cut','native-carry','native-carry-audit','native-residue','native-residue-prior','native-strict','native-context','native-context-audit','native-boundary','native-costcuts','native-run-grid','native-five','native-five-middle','native-context-prior','native-caps','native-close','native-five-min','native-odd','native-parity','native-queue-bound','native-queue-audit','native-runs','native-minimum','native-tuned-prior','native-four','native-four-short','native-four83','native-even','native-lift','native-tuned','native-unbounded','native-windows','native-short','native-period','native-three','native-peak','native-limit','native-dot','native-peak-verify','core-native-shift','native-exact','native-cycle','hanzi','hanzi-prior','hanzi-readers','native-bound','native-readers',
                 'core-auto-align','core-native-align','core-native-ascii','core-shared-rate','core','core-order','core-bytes','core-gap','core-rates','core-lengths','core-family','core-bits','core-peak','core-scale','core-double','core-three','core-three-middle','core-three-outer','core-three-example','core-triple-length','core-triple-price','core-triple-curve','core-triple-fill','core-three-raw','core-triple-weight','core-triple-all','core-triple-151','core-triple-short','core-triple-caps','core-triple-gallery','core-java','reader-cores','reader-peaks','reader-curve','reader-raw','reader-implicit','core-word-bounds','core-cycle','core-cycle-bound','core-cycle-prior','core-suffix','core-euro-all','core-triple-bytes','core-spine-bytes','core-native','core-implicit','core-euro-short','core-word-examples','core-spine','core-spine-two','extra-words','core-byte-join','core-euro','core-four','core-four-price','core-four-all','core-four-curve'):
        files.append(ROOT/f'out/replay-{name}.txt')
    assert len(set(files))==len(files)
    with ZipFile(target,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
        z.write(ROOT/'CORE_FAMILY.md','README.md')
        for p in files:
            z.write(p,p.relative_to(ROOT))


def build(target):
    pack(target)
    with TemporaryDirectory() as tmp, ZipFile(target) as z:
        assert z.testzip() is None
        z.extractall(tmp)
        work = Path(tmp)
        env = dict(os.environ,PYTHONPATH=str(ROOT/'.deps'),NODE_PATH=str(ROOT/'node_modules'))
        source = ROOT/'.tmp/zxing.tar.gz'
        if source.exists():
            (work/'.tmp').mkdir()
            (work/'.tmp/zxing.tar.gz').write_bytes(source.read_bytes())
        for script,label in [('native_shift','core-native-shift'),('auto_align','core-auto-align'),('native_align','core-native-align'),
                             ('native_ascii','core-native-ascii'),('shared_rate','core-shared-rate'),
                             ('order','core-order'),('gap','core-gap'),('rates','core-rates'),('lengths','core-lengths'),
                             ('bytes','core-bytes'),('floor','core'),('family','core-family'),('bits','core-bits'),
                             ('peak','core-peak'),('scale','core-scale'),('double','core-double'),
                             ('three','core-three'),('three_middle','core-three-middle'),
                             ('three_outer','core-three-outer'),
                             ('three_example','core-three-example'),('triple_length','core-triple-length'),
                             ('triple_price','core-triple-price'),('triple_curve','core-triple-curve'),
                             ('triple_fill','core-triple-fill'),('three_raw','core-three-raw'),
                             ('triple_gallery','core-triple-gallery'),('triple_weight','core-triple-weight'),
                             ('triple_bytes','core-triple-bytes'),('triple_151','core-triple-151'),
                             ('triple_short','core-triple-short'),('triple_caps','core-triple-caps'),('triple_all','core-triple-all'),
                             ('spine','core-spine'),('spine_two','core-spine-two'),('byte_join','core-byte-join'),
                             ('word_bounds','core-word-bounds'),('word_examples','core-word-examples'),
                             ('euro_short','core-euro-short'),
                             ('euro_all','core-euro-all'),('implicit','core-implicit'),
                             ('cycle','core-cycle'),('cycle_bound','core-cycle-bound'),('suffix','core-suffix'),
                             ('spine_bytes','core-spine-bytes'),('euro','core-euro'),('native','core-native'),
                             ('four','core-four'),('four_price','core-four-price'),
                             ('four_all','core-four-all'),('four_curve','core-four-curve')]:
            log = check_output([sys.executable,'-Bu' if script=='word_bounds' else '-B',f'core_{script}.py'],cwd=tmp,env=env)
            assert log==z.read(f'out/replay-{label}.txt')
            print('Replayed',label,flush=True)
        for name,label in [('hanzi_bound','hanzi'),('native_bound','native-bound'),
                           ('native_exact_check','native-exact'),('native_cycle','native-cycle'),
                           ('native_peak','native-peak'),('native_limit','native-limit'),
                           ('native_short','native-short'),('native_period','native-period'),
                           ('native_carry','native-carry'), ('native_carry_audit','native-carry-audit'),
                           ('native_cut','native-cut'), ('native_middle','native-middle'),
                           ('native_cut_four','native-cut-four'), ('native_middle_four','native-middle-four'),
                           ('native_wide','native-wide'), ('native_narrow','native-narrow'), ('native_examples','native-examples'),
                           ('native_atlas','native-atlas'),
                           ('native_strict','native-strict'), ('native_residue','native-residue'),
                           ('native_context','native-context'),
                           ('native_context_audit','native-context-audit'),
                           ('native_boundary','native-boundary'),
                           ('native_costcuts','native-costcuts'),
                           ('native_run_grid','native-run-grid'),
                           ('native_five','native-five'),
                           ('native_five_middle','native-five-middle'),
                           ('native_caps','native-caps'),
                           ('native_close','native-close'),
                           ('native_five_min','native-five-min'),
                           ('native_odd','native-odd'),
                           ('native_parity','native-parity'),
                           ('native_queue_bound','native-queue-bound'),
                           ('native_queue_audit','native-queue-audit'),
                           ('native_runs','native-runs'),
                           ('native_minimum','native-minimum'),('native_fast','native-fast'),
                           ('native_four','native-four'),('native_four_short','native-four-short'),
                           ('native_four83','native-four83'),('native_even','native-even'),
                           ('native_lift','native-lift'),('native_tuned','native-tuned'),('native_unbounded','native-unbounded'),
                           ('native_three','native-three'),('native_windows','native-windows'),('native_dot','native-dot'),('native_peak_verify','native-peak-verify')]:
            log = check_output([sys.executable,'-B',name+'.py'],cwd=tmp,env=env)
            assert log==z.read(f'out/replay-{label}.txt')
        replay_native(work,env,z)
        log = check_output([sys.executable,'-B','extra_words_check.py'],cwd=tmp,env=env)
        assert log==z.read('out/replay-extra-words.txt')
        check_output([sys.executable,'-B','-m','unittest','test_native_absolute','test_native_run_floor','test_native_transfer','test_native_strict_grid','test_native_strict_peak','test_native_strict_atlas','test_native_strict_five','test_native_winners','test_native_strict_endpoints','test_native_tie_discount','test_native_strict_deeper','test_native_kanji_credit','test_native_strict_ten','test_native_gain','test_native_saving_atlas','test_native_saving_period','test_native_deficit','test_native_frontier_counts_audit','test_native_frontier','test_native_frontier_atlas','test_native_open_length','test_native_strict_repeats','test_native_ties','test_native_transfer_counts','test_native_strict_length','test_native_length_atlas','test_native_records','test_native_score','test_native_speed','test_native_four_prices','test_native_fast','test_native_carry','test_native_context','test_native_caps','test_native_four','test_native_short','test_native_peak','test_hanzi','test_native_pair','test_core_implicit','test_extra_words','test_core_euro','test_core_byte_join','test_core_encode','test_core_double','test_core_triple','test_core_four'],cwd=tmp,env=env)
        for name in z.namelist():
            if name.startswith(('out/hanzi','out/native-','out/core','out/extra-words')):
                assert (work/name).read_bytes()==z.read(name)
        assert (work/'out/qr-comparison.html').read_bytes()==z.read('out/qr-comparison.html')
        print('Matched every output and all PNG files')
    print(target.name,target.stat().st_size,sha256(target.read_bytes()).hexdigest())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    build(Path(sys.argv[1]))
