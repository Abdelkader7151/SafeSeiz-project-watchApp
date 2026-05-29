import 'package:flutter/material.dart';
import 'package:flutter/gestures.dart';
import 'login.dart';
import 'personal_info.dart';

class RegistrationPage extends StatefulWidget {
  const RegistrationPage({super.key});

  @override
  State<RegistrationPage> createState() => _RegistrationPageState();
}

class _RegistrationPageState extends State<RegistrationPage> {
  final _usernameController = TextEditingController();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  final _confirmPasswordController = TextEditingController();
  bool _obscurePassword = true;
  bool _obscureConfirmPassword = true;
  final bool _isLoading = false;

  @override
  void dispose() {
    _usernameController.dispose();
    _emailController.dispose();
    _passwordController.dispose();
    _confirmPasswordController.dispose();
    super.dispose();
  }

  void _handleRegister() {
    // Validate inputs
    if (_usernameController.text.isEmpty ||
        _emailController.text.isEmpty ||
        _passwordController.text.isEmpty ||
        _confirmPasswordController.text.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please fill in all fields')),
      );
      return;
    }

    // Validate password match
    if (_passwordController.text != _confirmPasswordController.text) {
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(const SnackBar(content: Text('Passwords do not match')));
      return;
    }

    // Validate password length
    if (_passwordController.text.length < 6) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Password must be at least 6 characters long'),
        ),
      );
      return;
    }

    Navigator.of(
      context,
    ).push(MaterialPageRoute(builder: (context) => const PersonalInfoPage()));
  }

  @override
  Widget build(BuildContext context) {
    const primaryBlue = Color(0xFF2D2DB8);
    const mutedBlue = Color(0xFF25148E);
    const inputBorder = Color(0xFFD8DCEA);

    return Scaffold(
      backgroundColor: const Color(0xFFF9FAFD),
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 14),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 340),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Align(
                    alignment: Alignment.centerLeft,
                    child: InkWell(
                      onTap: () => Navigator.of(context).pop(),
                      borderRadius: BorderRadius.circular(24),
                      child: Container(
                        width: 40,
                        height: 40,
                        decoration: BoxDecoration(
                          color: primaryBlue.withOpacity(0.08),
                          shape: BoxShape.circle,
                        ),
                        child: const Icon(
                          Icons.arrow_back_ios_new_rounded,
                          size: 17,
                          color: primaryBlue,
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(height: 20),
                  const _StepIndicator(activeStep: 1),
                  const SizedBox(height: 20),
                  const Text(
                    'Create account',
                    style: TextStyle(
                      fontSize: 44,
                      fontWeight: FontWeight.w700,
                      color: primaryBlue,
                      height: 1.0,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Step 1 of 3 - Account details',
                    style: TextStyle(
                      fontSize: 16,
                      color: mutedBlue.withOpacity(0.7),
                    ),
                  ),
                  const SizedBox(height: 24),
                  _buildInput(
                    label: 'Username',
                    hint: 'Choose a username',
                    controller: _usernameController,
                    borderColor: inputBorder,
                    focusColor: primaryBlue,
                  ),
                  const SizedBox(height: 14),
                  _buildInput(
                    label: 'Email address',
                    hint: 'Enter your email',
                    controller: _emailController,
                    borderColor: inputBorder,
                    focusColor: primaryBlue,
                    keyboardType: TextInputType.emailAddress,
                  ),
                  const SizedBox(height: 14),
                  _buildInput(
                    label: 'Password',
                    hint: 'Create a password',
                    controller: _passwordController,
                    borderColor: inputBorder,
                    focusColor: primaryBlue,
                    obscureText: _obscurePassword,
                    onChanged: (_) => setState(() {}),
                    suffix: IconButton(
                      onPressed: () {
                        setState(() {
                          _obscurePassword = !_obscurePassword;
                        });
                      },
                      icon: Icon(
                        _obscurePassword
                            ? Icons.visibility_outlined
                            : Icons.visibility_off_outlined,
                        color: const Color(0xFF9DA3B2),
                      ),
                    ),
                  ),
                  const SizedBox(height: 14),
                  _buildInput(
                    label: 'Confirm password',
                    hint: 'Repeat password',
                    controller: _confirmPasswordController,
                    borderColor: inputBorder,
                    focusColor: primaryBlue,
                    obscureText: _obscureConfirmPassword,
                    suffix: IconButton(
                      onPressed: () {
                        setState(() {
                          _obscureConfirmPassword = !_obscureConfirmPassword;
                        });
                      },
                      icon: Icon(
                        _obscureConfirmPassword
                            ? Icons.visibility_outlined
                            : Icons.visibility_off_outlined,
                        color: const Color(0xFF9DA3B2),
                      ),
                    ),
                  ),
                  const SizedBox(height: 14),
                  _buildStrengthSection(),
                  const SizedBox(height: 22),
                  SizedBox(
                    height: 58,
                    child: ElevatedButton(
                      onPressed: _isLoading ? null : _handleRegister,
                      style: ElevatedButton.styleFrom(
                        backgroundColor: primaryBlue,
                        foregroundColor: Colors.white,
                        elevation: 0,
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(14),
                        ),
                      ),
                      child: _isLoading
                          ? const SizedBox(
                              height: 20,
                              width: 20,
                              child: CircularProgressIndicator(
                                strokeWidth: 2,
                                valueColor: AlwaysStoppedAnimation<Color>(
                                  Colors.white,
                                ),
                              ),
                            )
                          : const Text(
                              'Continue',
                              style: TextStyle(
                                fontSize: 34,
                                fontWeight: FontWeight.w700,
                                height: 1.0,
                              ),
                            ),
                    ),
                  ),
                  const SizedBox(height: 14),
                  RichText(
                    textAlign: TextAlign.center,
                    text: TextSpan(
                      style: const TextStyle(
                        fontSize: 14,
                        color: Color(0xFF8F95A3),
                      ),
                      children: [
                        const TextSpan(text: 'Already have an account? '),
                        TextSpan(
                          text: 'Log in',
                          style: const TextStyle(
                            color: primaryBlue,
                            fontWeight: FontWeight.w700,
                          ),
                          recognizer: TapGestureRecognizer()
                            ..onTap = () {
                              Navigator.of(context).pushReplacement(
                                MaterialPageRoute(
                                  builder: (context) => const LoginPage(),
                                ),
                              );
                            },
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildInput({
    required String label,
    required String hint,
    required TextEditingController controller,
    required Color borderColor,
    required Color focusColor,
    TextInputType keyboardType = TextInputType.text,
    bool obscureText = false,
    Widget? suffix,
    ValueChanged<String>? onChanged,
  }) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label,
          style: const TextStyle(
            fontSize: 14,
            fontWeight: FontWeight.w600,
            color: Color(0xFF4A4F5E),
          ),
        ),
        const SizedBox(height: 8),
        TextField(
          controller: controller,
          keyboardType: keyboardType,
          obscureText: obscureText,
          onChanged: onChanged,
          decoration: InputDecoration(
            hintText: hint,
            hintStyle: const TextStyle(
              color: Color(0xFFBEC3CF),
              fontSize: 15,
              fontWeight: FontWeight.w500,
            ),
            filled: true,
            fillColor: Colors.white,
            contentPadding: const EdgeInsets.symmetric(
              horizontal: 16,
              vertical: 15,
            ),
            border: OutlineInputBorder(
              borderRadius: BorderRadius.circular(14),
              borderSide: BorderSide(color: borderColor),
            ),
            enabledBorder: OutlineInputBorder(
              borderRadius: BorderRadius.circular(14),
              borderSide: BorderSide(color: borderColor),
            ),
            focusedBorder: OutlineInputBorder(
              borderRadius: BorderRadius.circular(14),
              borderSide: BorderSide(color: focusColor, width: 1.6),
            ),
            suffixIcon: suffix,
          ),
        ),
      ],
    );
  }

  Widget _buildStrengthSection() {
    final strength = _passwordStrength(_passwordController.text);
    final filledSegments = strength.$1;
    final label = strength.$2;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: List.generate(4, (index) {
            return Expanded(
              child: Container(
                margin: EdgeInsets.only(right: index == 3 ? 0 : 6),
                height: 4,
                decoration: BoxDecoration(
                  color: index < filledSegments
                      ? const Color(0xFF2D2DB8)
                      : const Color(0xFFE1E4EE),
                  borderRadius: BorderRadius.circular(3),
                ),
              ),
            );
          }),
        ),
        const SizedBox(height: 8),
        RichText(
          text: TextSpan(
            style: const TextStyle(
              fontSize: 12,
              color: Color(0xFF9096A6),
              fontWeight: FontWeight.w500,
            ),
            children: [
              const TextSpan(text: 'Strength: '),
              TextSpan(
                text: label,
                style: const TextStyle(
                  color: Color(0xFFC8912C),
                  fontWeight: FontWeight.w700,
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }

  (int, String) _passwordStrength(String value) {
    if (value.isEmpty) {
      return (1, 'Fair');
    }

    final hasUpper = RegExp(r'[A-Z]').hasMatch(value);
    final hasLower = RegExp(r'[a-z]').hasMatch(value);
    final hasDigit = RegExp(r'[0-9]').hasMatch(value);
    final hasSymbol = RegExp(r'[^A-Za-z0-9]').hasMatch(value);

    int score = 0;
    if (value.length >= 8) score++;
    if (hasUpper && hasLower) score++;
    if (hasDigit) score++;
    if (hasSymbol) score++;

    if (score <= 1) return (1, 'Fair');
    if (score == 2) return (2, 'Good');
    if (score == 3) return (3, 'Strong');
    return (4, 'Very strong');
  }
}

class _StepIndicator extends StatelessWidget {
  const _StepIndicator({required this.activeStep});

  final int activeStep;

  @override
  Widget build(BuildContext context) {
    const activeColor = Color(0xFF2D2DB8);
    const inactiveColor = Color(0xFF25148E);

    Widget buildNode(int step) {
      final isActive = step == activeStep;
      return Container(
        width: 30,
        height: 30,
        decoration: BoxDecoration(
          shape: BoxShape.circle,
          color: isActive ? activeColor : inactiveColor.withOpacity(0.15),
          border: Border.all(
            color: isActive ? activeColor : inactiveColor.withOpacity(0.35),
            width: 1,
          ),
        ),
        alignment: Alignment.center,
        child: Text(
          '$step',
          style: TextStyle(
            fontSize: 13,
            fontWeight: FontWeight.w700,
            color: isActive ? Colors.white : inactiveColor,
          ),
        ),
      );
    }

    Widget connector() {
      return Expanded(
        child: Container(
          margin: const EdgeInsets.symmetric(horizontal: 8),
          height: 1.4,
          color: inactiveColor.withOpacity(0.25),
        ),
      );
    }

    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _StepItem(
          node: buildNode(1),
          label: 'Account',
          isActive: activeStep == 1,
        ),
        connector(),
        _StepItem(
          node: buildNode(2),
          label: 'Personal',
          isActive: activeStep == 2,
        ),
        connector(),
        _StepItem(
          node: buildNode(3),
          label: 'Medical',
          isActive: activeStep == 3,
        ),
      ],
    );
  }
}

class _StepItem extends StatelessWidget {
  const _StepItem({
    required this.node,
    required this.label,
    required this.isActive,
  });

  final Widget node;
  final String label;
  final bool isActive;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        node,
        const SizedBox(height: 6),
        Text(
          label,
          style: TextStyle(
            fontSize: 12,
            fontWeight: isActive ? FontWeight.w600 : FontWeight.w500,
            color: isActive ? const Color(0xFF2D2DB8) : const Color(0xFF9CA2B2),
          ),
        ),
      ],
    );
  }
}
