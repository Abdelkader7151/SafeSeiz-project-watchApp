import 'package:flutter/material.dart';

import 'home.dart';
import 'sos_emergency.dart';

class LogSeizureScreen extends StatefulWidget {
  const LogSeizureScreen({super.key});

  @override
  State<LogSeizureScreen> createState() => _LogSeizureScreenState();
}

class _LogSeizureScreenState extends State<LogSeizureScreen> {
  final _formKey = GlobalKey<FormState>();
  final _durationController = TextEditingController();
  final _triggerController = TextEditingController();
  final _notesController = TextEditingController();
  String _selectedType = 'Focal';

  @override
  void dispose() {
    _durationController.dispose();
    _triggerController.dispose();
    _notesController.dispose();
    super.dispose();
  }

  void _saveEntry() {
    if (!_formKey.currentState!.validate()) {
      return;
    }

    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Seizure event saved successfully')),
    );

    Navigator.of(context).pushAndRemoveUntil(
      MaterialPageRoute(builder: (context) => const HomePage()),
      (route) => false,
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF3F4FA),
      appBar: AppBar(
        backgroundColor: const Color(0xFFF3F4FA),
        elevation: 0,
        surfaceTintColor: const Color(0xFFF3F4FA),
        leading: IconButton(
          icon: const Icon(Icons.chevron_left_rounded, size: 28),
          color: const Color(0xFF3537C7),
          onPressed: () => Navigator.pop(context),
        ),
        title: const Text(
          'Log seizure',
          style: TextStyle(
            fontSize: 24,
            fontWeight: FontWeight.w800,
            color: Color(0xFF3537C7),
          ),
        ),
        centerTitle: false,
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(18, 8, 18, 22),
          child: Form(
            key: _formKey,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Record event details',
                  style: TextStyle(
                    color: Color(0xFF6F7588),
                    fontSize: 14,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                const SizedBox(height: 16),
                const Text(
                  'Seizure type',
                  style: TextStyle(
                    color: Color(0xFF3C4254),
                    fontSize: 14,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 8),
                DropdownButtonFormField<String>(
                  value: _selectedType,
                  items: const [
                    DropdownMenuItem(value: 'Focal', child: Text('Focal')),
                    DropdownMenuItem(
                      value: 'Tonic-clonic',
                      child: Text('Tonic-clonic'),
                    ),
                    DropdownMenuItem(value: 'Absence', child: Text('Absence')),
                    DropdownMenuItem(value: 'Unknown', child: Text('Unknown')),
                  ],
                  onChanged: (value) {
                    if (value != null) {
                      setState(() => _selectedType = value);
                    }
                  },
                  decoration: _inputDecoration('Choose type'),
                ),
                const SizedBox(height: 14),
                TextFormField(
                  controller: _durationController,
                  keyboardType: TextInputType.number,
                  decoration: _inputDecoration('Duration in minutes'),
                  validator: (value) {
                    if (value == null || value.trim().isEmpty) {
                      return 'Please add event duration';
                    }
                    return null;
                  },
                ),
                const SizedBox(height: 14),
                TextFormField(
                  controller: _triggerController,
                  decoration: _inputDecoration('Possible trigger (optional)'),
                ),
                const SizedBox(height: 14),
                TextFormField(
                  controller: _notesController,
                  minLines: 3,
                  maxLines: 5,
                  decoration: _inputDecoration('Notes (optional)'),
                ),
                const SizedBox(height: 22),
                SizedBox(
                  width: double.infinity,
                  height: 52,
                  child: ElevatedButton(
                    onPressed: _saveEntry,
                    style: ElevatedButton.styleFrom(
                      elevation: 0,
                      backgroundColor: const Color(0xFF3537C7),
                      foregroundColor: Colors.white,
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(14),
                      ),
                    ),
                    child: const Text(
                      'Save event',
                      style: TextStyle(
                        fontSize: 17,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ),
                ),
                const SizedBox(height: 10),
                SizedBox(
                  width: double.infinity,
                  height: 52,
                  child: OutlinedButton.icon(
                    onPressed: () {
                      Navigator.of(context).push(
                        MaterialPageRoute(
                          builder: (context) => const SosEmergencyAlertScreen(),
                        ),
                      );
                    },
                    style: OutlinedButton.styleFrom(
                      foregroundColor: const Color(0xFFD63E4E),
                      side: const BorderSide(
                        color: Color(0xFFD63E4E),
                        width: 1.6,
                      ),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(14),
                      ),
                    ),
                    icon: const Icon(Icons.warning_amber_rounded),
                    label: const Text(
                      'Trigger emergency SOS',
                      style: TextStyle(
                        fontWeight: FontWeight.w700,
                        fontSize: 16,
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  InputDecoration _inputDecoration(String hint) {
    return InputDecoration(
      hintText: hint,
      hintStyle: const TextStyle(color: Color(0xFF9CA2B3), fontSize: 14),
      filled: true,
      fillColor: Colors.white,
      contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 14),
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: Color(0xFFD9DDEA)),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: Color(0xFFD9DDEA)),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: Color(0xFF3537C7), width: 1.4),
      ),
    );
  }
}
