import 'package:flutter/material.dart';
import 'splash.dart';

class SettingsPage extends StatefulWidget {
  const SettingsPage({super.key});

  @override
  State<SettingsPage> createState() => _SettingsPageState();
}

class _SettingsPageState extends State<SettingsPage> {
  bool medicationReminders = true;
  bool sosAlerts = true;
  bool weeklyReport = false;
  bool darkMode = false;
  bool dataBackup = true;

  @override
  Widget build(BuildContext context) {
    const brandBlue = Color(0xFF3537C7);

    return Scaffold(
      backgroundColor: const Color(0xFFF3F4FA),
      body: SafeArea(
        child: Column(
          children: [
            Expanded(
              child: SingleChildScrollView(
                padding: const EdgeInsets.fromLTRB(18, 12, 18, 16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        const Text(
                          'Settings',
                          style: TextStyle(
                            color: brandBlue,
                            fontWeight: FontWeight.w800,
                            fontSize: 34,
                            height: 1,
                          ),
                        ),
                        const Spacer(),
                        IconButton(
                          onPressed: () {},
                          splashRadius: 18,
                          icon: const Icon(
                            Icons.more_horiz,
                            color: Color(0xFF777C8D),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 6),
                    const Divider(height: 1, color: Color(0xFFE1E3EB)),
                    const SizedBox(height: 14),
                    _buildAccountCard(),
                    const SizedBox(height: 18),
                    _sectionTitle('Notifications'),
                    const SizedBox(height: 8),
                    _sectionCard(
                      children: [
                        _toggleTile(
                          title: 'Medication reminders',
                          subtitle: 'Alert before each dose',
                          value: medicationReminders,
                          onChanged: (v) =>
                              setState(() => medicationReminders = v),
                          activeColor: brandBlue,
                          showDivider: true,
                        ),
                        _toggleTile(
                          title: 'SOS alerts',
                          subtitle: 'Notify emergency contacts',
                          value: sosAlerts,
                          onChanged: (v) => setState(() => sosAlerts = v),
                          activeColor: brandBlue,
                          showDivider: true,
                        ),
                        _toggleTile(
                          title: 'Weekly report',
                          subtitle: 'Summary every Sunday',
                          value: weeklyReport,
                          onChanged: (v) => setState(() => weeklyReport = v),
                          activeColor: brandBlue,
                          showDivider: false,
                        ),
                      ],
                    ),
                    const SizedBox(height: 16),
                    _sectionTitle('Preferences'),
                    const SizedBox(height: 8),
                    _sectionCard(
                      children: [
                        _valueTile(
                          title: 'Language',
                          value: 'English',
                          showDivider: true,
                        ),
                        _toggleValueTile(
                          title: 'Dark mode',
                          value: darkMode ? 'On' : 'Off',
                          onTap: () => setState(() => darkMode = !darkMode),
                          showDivider: true,
                        ),
                        _toggleValueTile(
                          title: 'Data backup',
                          value: dataBackup ? 'On' : 'Off',
                          onTap: () => setState(() => dataBackup = !dataBackup),
                          showDivider: false,
                        ),
                      ],
                    ),
                    const SizedBox(height: 20),
                    SizedBox(
                      width: double.infinity,
                      height: 50,
                      child: OutlinedButton(
                        onPressed: () {
                          Navigator.of(
                            context,
                            rootNavigator: true,
                          ).pushAndRemoveUntil(
                            MaterialPageRoute(
                              builder: (context) => const SplashScreen(),
                            ),
                            (route) => false,
                          );
                        },
                        style: OutlinedButton.styleFrom(
                          foregroundColor: const Color(0xFFD95353),
                          side: const BorderSide(color: Color(0xFFE7B6B6)),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(14),
                          ),
                        ),
                        child: const Text(
                          'Log out',
                          style: TextStyle(
                            fontSize: 22,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildAccountCard() {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
      decoration: BoxDecoration(
        color: const Color(0xFFE8EAF2),
        borderRadius: BorderRadius.circular(14),
      ),
      child: Row(
        children: [
          Container(
            width: 36,
            height: 36,
            alignment: Alignment.center,
            decoration: const BoxDecoration(
              color: Color(0xFF3537C7),
              shape: BoxShape.circle,
            ),
            child: const Text(
              'S',
              style: TextStyle(
                color: Colors.white,
                fontWeight: FontWeight.w700,
              ),
            ),
          ),
          const SizedBox(width: 10),
          const Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Sara Ahmed',
                  style: TextStyle(
                    color: Color(0xFF2C3140),
                    fontWeight: FontWeight.w700,
                    fontSize: 17,
                  ),
                ),
                SizedBox(height: 1),
                Text(
                  'sara.ahmed@email.com',
                  style: TextStyle(
                    color: Color(0xFF8D93A4),
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ],
            ),
          ),
          const Icon(Icons.chevron_right, color: Color(0xFFAAB0C0), size: 20),
        ],
      ),
    );
  }

  Widget _sectionCard({required List<Widget> children}) {
    return Container(
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: const Color(0xFFE4E6F0)),
      ),
      child: Column(children: children),
    );
  }

  Widget _toggleTile({
    required String title,
    required String subtitle,
    required bool value,
    required ValueChanged<bool> onChanged,
    required Color activeColor,
    required bool showDivider,
  }) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 8),
      decoration: BoxDecoration(
        border: showDivider
            ? const Border(bottom: BorderSide(color: Color(0xFFE9EBF3)))
            : null,
      ),
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: const TextStyle(
                    color: Color(0xFF2D3241),
                    fontSize: 16,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 1),
                Text(
                  subtitle,
                  style: const TextStyle(
                    color: Color(0xFFA1A6B6),
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ],
            ),
          ),
          Switch(
            value: value,
            onChanged: onChanged,
            activeColor: Colors.white,
            activeTrackColor: activeColor,
            inactiveThumbColor: Colors.white,
            inactiveTrackColor: const Color(0xFFD1D4DE),
          ),
        ],
      ),
    );
  }

  Widget _valueTile({
    required String title,
    required String value,
    required bool showDivider,
  }) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
      decoration: BoxDecoration(
        border: showDivider
            ? const Border(bottom: BorderSide(color: Color(0xFFE9EBF3)))
            : null,
      ),
      child: Row(
        children: [
          Expanded(
            child: Text(
              title,
              style: const TextStyle(
                color: Color(0xFF2D3241),
                fontWeight: FontWeight.w700,
                fontSize: 16,
              ),
            ),
          ),
          Text(
            value,
            style: const TextStyle(
              color: Color(0xFF424DB0),
              fontWeight: FontWeight.w700,
              fontSize: 15,
            ),
          ),
          const SizedBox(width: 4),
          const Icon(Icons.chevron_right, color: Color(0xFFAAB0C0), size: 18),
        ],
      ),
    );
  }

  Widget _toggleValueTile({
    required String title,
    required String value,
    required VoidCallback onTap,
    required bool showDivider,
  }) {
    return InkWell(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
        decoration: BoxDecoration(
          border: showDivider
              ? const Border(bottom: BorderSide(color: Color(0xFFE9EBF3)))
              : null,
        ),
        child: Row(
          children: [
            Expanded(
              child: Text(
                title,
                style: const TextStyle(
                  color: Color(0xFF2D3241),
                  fontWeight: FontWeight.w700,
                  fontSize: 16,
                ),
              ),
            ),
            Text(
              value,
              style: TextStyle(
                color: value == 'On'
                    ? const Color(0xFF37A66B)
                    : const Color(0xFF9095A6),
                fontWeight: FontWeight.w700,
                fontSize: 15,
              ),
            ),
            const SizedBox(width: 4),
            const Icon(Icons.chevron_right, color: Color(0xFFAAB0C0), size: 18),
          ],
        ),
      ),
    );
  }

  Widget _sectionTitle(String title) {
    return Text(
      title.toUpperCase(),
      style: const TextStyle(
        color: Color(0xFFA6ABBA),
        fontWeight: FontWeight.w800,
        fontSize: 13,
        letterSpacing: 0.9,
      ),
    );
  }
}
