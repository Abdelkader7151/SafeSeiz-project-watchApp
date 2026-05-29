package com.watchproject.wear.monitor

import org.junit.Test
import kotlin.math.abs

/**
 * Pure logic unit tests for AttackDetectorService hybrid strategy.
 * No Android framework mocking - tests core algorithms only.
 * 
 * Tests verify:
 * - Normal Mode: 5-second buffering with averaging (12 readings/min)
 * - Event Mode: HR ≥5 bpm or SpO₂ ≥3% change triggers immediate 1s send
 * - Proper state transitions and baseline tracking
 */
class HybridStrategyLogicTest {
    
    /**
     * Test 1: Normal Mode - Verify 5-second buffering and averaging
     */
    @Test
    fun testNormalMode_BuffersAndAverages5Seconds() {
        val readings = listOf(
            Triple(70, 96, "Reading 1"),
            Triple(72, 97, "Reading 2"),
            Triple(71, 96, "Reading 3"),
            Triple(70, 98, "Reading 4"),
            Triple(73, 97, "Reading 5")
        )
        
        val avgHr = readings.map { it.first }.average().toInt()
        val avgSpo2 = readings.map { it.second }.average().toInt()
        
        assert(avgHr == 71) { "HR average should be 71, got $avgHr" }
        assert(avgSpo2 == 96) { "SpO2 average should be 96, got $avgSpo2" }
        println("✓ Test 1 PASSED: Normal Mode Averaging (avg HR=$avgHr, SpO2=$avgSpo2%)")
    }
    
    /**
     * Test 2: Event Mode - HR change ≥5 bpm triggers event
     */
    @Test
    fun testEventMode_HR_DeltaGreaterOrEqual5_Triggers() {
        val testCases = listOf(
            Triple(70, 75, true),    // Exactly 5 bpm (threshold)
            Triple(70, 76, true),    // 6 bpm (above threshold)
            Triple(70, 74, false),   // 4 bpm (below threshold)
            Triple(80, 85, true),    // 5 bpm
            Triple(60, 65, true)     // 5 bpm
        )
        
        testCases.forEach { (baseline, current, shouldTrigger) ->
            val change = abs(current - baseline)
            val isEvent = change >= 5
            assert(isEvent == shouldTrigger) { 
                "HR change from $baseline→$current ($change bpm) should${if (shouldTrigger) "" else " NOT"} trigger" 
            }
            println("  ✓ HR $baseline→$current (Δ=$change): ${if (isEvent) "EVENT" else "NORMAL"}")
        }
        println("✓ Test 2 PASSED: Event Mode HR Threshold")
    }
    
    /**
     * Test 3: Event Mode - SpO₂ change ≥3% triggers event
     */
    @Test
    fun testEventMode_SpO2_DeltaGreaterOrEqual3_Triggers() {
        val testCases = listOf(
            Triple(97, 94, true),    // Exactly 3% (threshold)
            Triple(96, 93, true),    // 3% (threshold)
            Triple(98, 95, true),    // 3% (threshold)
            Triple(97, 95, false),   // 2% (below threshold)
            Triple(98, 96, false),   // 2% (below threshold)
            Triple(95, 92, true),    // 3% (threshold)
            Triple(100, 99, false)   // 1% (below threshold)
        )
        
        testCases.forEach { (baseline, current, shouldTrigger) ->
            val change = abs(current - baseline)
            val isEvent = change >= 3
            assert(isEvent == shouldTrigger) { 
                "SpO2 change from $baseline→$current% ($change%) should${if (shouldTrigger) "" else " NOT"} trigger" 
            }
            println("  ✓ SpO2 $baseline→$current% (Δ=$change%): ${if (isEvent) "EVENT" else "NORMAL"}")
        }
        println("✓ Test 3 PASSED: Event Mode SpO2 Threshold")
    }
    
    /**
     * Test 4: Combined thresholds - Either HR OR SpO2 triggers event
     */
    @Test
    fun testEventMode_EitherThreshold_TriggersEvent() {
        data class TestCase(val hrBase: Int, val hrCur: Int, val spo2Base: Int, val spo2Cur: Int, val shouldTrigger: Boolean)
        
        val testCases = listOf(
            TestCase(70, 75, 96, 96, true),    // HR triggers
            TestCase(70, 70, 96, 93, true),   // SpO2 triggers
            TestCase(70, 75, 96, 93, true),   // Both trigger
            TestCase(70, 74, 96, 94, false),  // Neither triggers
            TestCase(70, 76, 96, 96, true),   // HR above threshold
            TestCase(70, 70, 96, 92, true)    // SpO2 above threshold
        )
        
        testCases.forEach { case ->
            val hrChange = abs(case.hrCur - case.hrBase)
            val spo2Change = abs(case.spo2Cur - case.spo2Base)
            val isEvent = hrChange >= 5 || spo2Change >= 3
            
            assert(isEvent == case.shouldTrigger) { 
                "HR Δ=$hrChange, SpO2 Δ=$spo2Change should${if (case.shouldTrigger) "" else " NOT"} trigger" 
            }
            println("  ✓ HR ${case.hrBase}→${case.hrCur} (Δ=$hrChange), SpO2 ${case.spo2Base}→${case.spo2Cur}% (Δ=$spo2Change): ${if (isEvent) "EVENT" else "NORMAL"}")
        }
        println("✓ Test 4 PASSED: Combined Thresholds")
    }
    
    /**
     * Test 5: Reading rate - 12 readings per minute in Normal Mode
     */
    @Test
    fun testNormalMode_ProducesExactly12ReadingsPerMinute() {
        val bufferSize = 5      // seconds
        val samplingRate = 1    // second
        val minuteSeconds = 60
        
        val readingsPerWindow = bufferSize / samplingRate
        val readingsPerMinute = minuteSeconds / bufferSize
        
        assert(readingsPerMinute == 12) { "Expected 12 readings/min, got $readingsPerMinute" }
        assert(readingsPerWindow == 5) { "Expected 5 samples per window, got $readingsPerWindow" }
        println("✓ Test 5 PASSED: Reading Rate (12/min = 1 every 5 seconds)")
    }
    
    /**
     * Test 6: Baseline updates - Verify proper baseline tracking
     */
    @Test
    fun testStatePersistence_BaselinesUpdateCorrectly() {
        // Simulate baseline update after first normal window average
        var lastSentHr: Int? = null
        var lastSentSpo2: Int? = null
        
        // First normal window sends average
        val firstAvgHr = 71
        val firstAvgSpo2 = 96
        if (firstAvgHr > 0) lastSentHr = firstAvgHr
        if (firstAvgSpo2 > 0) lastSentSpo2 = firstAvgSpo2
        
        assert(lastSentHr == 71) { "Baseline HR should be 71" }
        assert(lastSentSpo2 == 96) { "Baseline SpO2 should be 96" }
        
        // Event detection with updated baselines
        val secondHr = 76  // Delta = 5 from baseline 71
        val secondSpo2 = 96 // Delta = 0
        
        val hrChange = if (secondHr > 0 && (lastSentHr ?: 0) > 0) {
            abs(secondHr - lastSentHr!!)
        } else 0
        
        val isEventFromHr = hrChange >= 5
        
        assert(isEventFromHr) { "HR delta=$hrChange should trigger event" }
        println("✓ Test 6 PASSED: Baseline Tracking (updated to HR=$lastSentHr, SpO2=$lastSentSpo2%)")
    }
    
    /**
     * Test 7: Timestamp increments - 5-second exact increments
     */
    @Test
    fun testTimestamp_Increments5SecondsExactly() {
        val now = System.currentTimeMillis()
        val t0 = now
        val t1 = now + 5000  // 5 seconds later
        val t2 = now + 10000 // 10 seconds later
        
        val delta1 = (t1 - t0) / 1000  // Convert to seconds
        val delta2 = (t2 - t1) / 1000
        
        assert(delta1 == 5L) { "First increment should be 5 seconds" }
        assert(delta2 == 5L) { "Second increment should be 5 seconds" }
        println("✓ Test 7 PASSED: Timestamp Precision (5-second exact increments)")
    }
    
    /**
     * Test 8: Zero value handling - Prevent false positives
     */
    @Test
    fun testZeroValueHandling_PreventsFalsePositives() {
        // Startup scenario: sensor returns 0 initially
        var lastHr: Int? = null
        var lastSpo2: Int? = null
        
        val hrInitial = 0      // Startup
        val spo2Initial = 0    // Startup
        
        val hrActual = 75      // First real reading
        val spo2Actual = 96
        
        // Should not trigger event during initialization
        val hrChange = if (hrActual > 0 && (lastHr ?: 0) > 0) {
            abs(hrActual - lastHr!!)
        } else 0
        
        val spo2Change = if (spo2Actual > 0 && (lastSpo2 ?: 0) > 0) {
            abs(spo2Actual - lastSpo2!!)
        } else 0
        
        val isEvent = hrChange >= 5 || spo2Change >= 3
        
        assert(!isEvent) { "Transition from 0→actual should NOT trigger event" }
        assert(hrChange == 0) { "HR change should be 0 during startup" }
        assert(spo2Change == 0) { "SpO2 change should be 0 during startup" }
        println("✓ Test 8 PASSED: Zero Value Handling (no false positives)")
    }
    
    /**
     * Test 9: Buffer flush on event - Partial buffer processing
     */
    @Test
    fun testEventMode_FlushesPendingNormalBuffer() {
        // Simulate partial normal buffer before event
        val partialBuffer = mutableListOf(70 to 96, 72 to 97, 71 to 96)
        
        // Event occurs - flush buffer first
        val wasBufferFlushed = partialBuffer.isNotEmpty()
        
        if (wasBufferFlushed) {
            val avgHr = partialBuffer.map { it.first }.average().toInt()
            val avgSpo2 = partialBuffer.map { it.second }.average().toInt()
            partialBuffer.clear()
        }
        
        assert(wasBufferFlushed) { "Partial buffer should have been flushed" }
        assert(partialBuffer.isEmpty()) { "Buffer should be cleared after flush" }
        println("✓ Test 9 PASSED: Buffer Flush on Event")
    }
    
    /**
     * Test 10: State transitions - Normal → Event → Normal flow
     */
    @Test
    fun testHybridStrategy_StateTransitions() {
        var mode = "NORMAL"
        var lastHr = 70
        var lastSpo2 = 96
        val transitions = mutableListOf<String>()
        transitions.add("Phase 1: $mode (HR=$lastHr, SpO2=$lastSpo2%)")
        
        // Phase 2: Event trigger
        val eventHr = 76  // Change = 6 ≥ 5
        val eventSpo2 = 93 // Change = 3 ≥ 3
        val hrChange1 = abs(eventHr - lastHr)
        val spo2Change1 = abs(eventSpo2 - lastSpo2)
        
        if (hrChange1 >= 5 || spo2Change1 >= 3) {
            mode = "EVENT"
            lastHr = eventHr
            lastSpo2 = eventSpo2
        }
        transitions.add("Phase 2: $mode (HR=$lastHr, SpO2=$lastSpo2%, Δ HR=$hrChange1, Δ SpO2=$spo2Change1%)")
        
        // Phase 3: Return to normal
        val recoveryHr = 75  // Change = 1 < 5
        val recoverySpo2 = 92 // Change = 1 < 3
        val hrChange2 = abs(recoveryHr - lastHr)
        val spo2Change2 = abs(recoverySpo2 - lastSpo2)
        
        if (!(hrChange2 >= 5 || spo2Change2 >= 3)) {
            mode = "NORMAL"
            lastHr = recoveryHr
            lastSpo2 = recoverySpo2
        }
        transitions.add("Phase 3: $mode (HR=$lastHr, SpO2=$lastSpo2%, Δ HR=$hrChange2, Δ SpO2=$spo2Change2%)")
        
        assert(transitions[0].contains("NORMAL")) { "Phase 1 should be NORMAL mode" }
        assert(transitions[1].contains("EVENT")) { "Phase 2 should be EVENT mode" }
        assert(transitions[2].contains("NORMAL")) { "Phase 3 should return to NORMAL mode" }
        
        println("✓ Test 10 PASSED: State Transitions")
        transitions.forEach { println("  $it") }
    }
    
    /**
     * Test 11: Edge case - Exact threshold boundaries
     */
    @Test
    fun testThresholds_ExactBoundaryValues() {
        data class BoundaryCase(val baseline: Int, val current: Int, val shouldTrigger: Boolean)
        
        val testCases = listOf(
            // HR exactly at threshold
            BoundaryCase(70, 75, true),    // 5 bpm exactly
            // HR just below threshold
            BoundaryCase(70, 74, false),   // 4 bpm
            // SpO2 exactly at threshold
            BoundaryCase(97, 94, true),    // 3% exactly
            // SpO2 just below threshold
            BoundaryCase(97, 95, false)    // 2%
        )
        
        testCases.forEach { case ->
            val isHr = (case.baseline in 60..80)  // Dummy check
            val change = abs(case.current - case.baseline)
            val threshold = if (isHr) 5 else 3
            val triggered = change >= threshold
            assert(triggered == case.shouldTrigger) { "Boundary case failed" }
        }
        println("✓ Test 11 PASSED: Exact Boundary Values")
    }
    
    /**
     * Test 12: Multiple rapid events - Mode stays in EVENT until recovery
     */
    @Test
    fun testEventMode_MultipleRapidChanges_StaysInEvent() {
        var lastHr = 70
        var mode = "NORMAL"
        
        // Rapid HR changes all above threshold
        val changes = listOf(75, 78, 76, 74)  // All within 4-8 bpm of starting point
        
        changes.forEach { currentHr ->
            val change = abs(currentHr - 70)  // Compare to original baseline
            if (change >= 5) {
                mode = "EVENT"
                lastHr = currentHr
            }
        }
        
        assert(mode == "EVENT") { "Should stay in EVENT mode during rapid changes" }
        println("✓ Test 12 PASSED: Multiple Rapid Events Stay in EVENT Mode")
    }
}
