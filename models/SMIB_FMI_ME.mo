model SMIB_FMI_ME "SMIB with AVR/PSS and explicit FMI output signals"
  type Modelica_Blocks_Types_Init = enumeration(NoInit, SteadyState, InitialState, InitialOutput);
  type Modelica_Blocks_Types_LimiterHomotopy = enumeration(NoHomotopy, Linear, UpperLimit, LowerLimit);
  constant String fmuWorkingDir = "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/me-import-boolean";
  parameter Integer logLevel = 3 "log level used during the loading of FMU" annotation(
    Dialog(tab = "FMI", group = "Enable logging"));
  parameter Boolean debugLogging = false "enables the FMU simulation logging" annotation(
    Dialog(tab = "FMI", group = "Enable logging"));
  Real G1_avr_vf1;
  Real G1_avr_vm;
  Real G1_avr_vr;
  Real G1_machine_delta "Rotor angle";
  Real G1_machine_e1d "d-axis transient voltage";
  Real G1_machine_e1q "q-axis transient voltage";
  Real G1_machine_e2d "d-axis sub-transient voltage";
  Real G1_machine_e2q "q-axis sub-transient voltage";
  Real G1_machine_w "Rotor speed [pu]";
  Real G1_pss_derivativeLag_TF_x_scaled_1_ "Scaled vector x";
  Real G1_pss_imLeadLag_TF_x_scaled_1_ "Scaled vector x";
  Real G1_pss_imLeadLag1_TF_x_scaled_1_ "Scaled vector x";
  Real der_G1_avr_vf1_;
  Real der_G1_avr_vm_;
  Real der_G1_avr_vr_;
  Real der_G1_machine_delta_ "der(Rotor angle)";
  Real der_G1_machine_e1d_ "der(d-axis transient voltage)";
  Real der_G1_machine_e1q_ "der(q-axis transient voltage)";
  Real der_G1_machine_e2d_ "der(d-axis sub-transient voltage)";
  Real der_G1_machine_e2q_ "der(q-axis sub-transient voltage)";
  Real der_G1_machine_w_ "der(Rotor speed [pu])";
  Real der_G1_pss_derivativeLag_TF_x_scaled_1__ "der(Scaled vector x)";
  Real der_G1_pss_imLeadLag_TF_x_scaled_1__ "der(Scaled vector x)";
  Real der_G1_pss_imLeadLag1_TF_x_scaled_1__ "der(Scaled vector x)";
  Real B1_angle "Bus voltage angle";
  Real B1_angleDisplay "Angle in degrees for display purposes";
  Real B1_p_ii "Imaginary part of the current";
  Real B1_p_ir "Real part of the current";
  Real B2_angle "Bus voltage angle";
  Real B2_angleDisplay "Angle in degrees for display purposes";
  Real B2_p_ii "Imaginary part of the current";
  Real B2_p_ir "Real part of the current";
  Real B2_v "Bus voltage magnitude";
  Real B3_angle "Bus voltage angle";
  Real B3_angleDisplay "Angle in degrees for display purposes";
  Real B3_p_ii "Imaginary part of the current";
  Real B3_p_ir "Real part of the current";
  Real B3_v "Bus voltage magnitude";
  Real G1_P "Active power";
  Real G1_Q "Reactive power";
  Real G1_avr_v;
  Real G1_avr_vf;
  Real G1_avr_vf0;
  Real G1_avr_vs;
  Real G1_machine_P "Active power [pu]";
  Real G1_machine_Q "Reactive power [pu]";
  Real G1_machine_anglev "Bus voltage angle";
  Real G1_machine_id "d-axis current";
  Real G1_machine_iq "q-axis current";
  Real G1_machine_vd "d-axis voltage";
  Real G1_machine_vq "q-axis voltage";
  Real G1_pss_derivativeLag_TF_x_1_ "State of transfer function from controller canonical form";
  Real G1_pss_derivativeLag_TF_y "Connector of Real output signal";
  Real G1_pss_derivativeLag_y "Connector of Real output signal";
  Real G1_pss_imLeadLag_TF_x_1_ "State of transfer function from controller canonical form";
  Real G1_pss_imLeadLag_TF_y "Connector of Real output signal";
  Real G1_pss_imLeadLag_y "Connector of Real output signal";
  Real G1_pss_imLeadLag1_TF_x_1_ "State of transfer function from controller canonical form";
  Real G1_pss_imLeadLag1_TF_y "Connector of Real output signal";
  Real G1_pss_limiter_u "Connector of Real input signal";
  Real fault_p_ii "Imaginary part of the current";
  Real fault_p_ir "Real part of the current";
  Real infinite_bus_P "Active Power absorbed by the Infinite bus";
  Real infinite_bus_Q "Reactive Power absorbed by the Infinite bus";
  Real infinite_bus_p_ii "Imaginary part of the current";
  Real infinite_bus_p_ir "Real part of the current";
  Real infinite_bus_p_vi "Imaginary part of the voltage";
  Real infinite_bus_p_vr "Real part of the voltage";
  Real line_1_P12;
  Real line_1_P21;
  Real line_1_Q12;
  Real line_1_Q21;
  Real line_1_ir_im "Imaginary part of complex number";
  Real line_1_ir_re "Real part of complex number";
  Real line_1_is_im "Imaginary part of complex number";
  Real line_1_is_re "Real part of complex number";
  Real line_2_P12;
  Real line_2_P21;
  Real line_2_Q12;
  Real line_2_Q21;
  Real line_2_ir_im "Imaginary part of complex number";
  Real line_2_ir_re "Real part of complex number";
  Real line_2_is_im "Imaginary part of complex number";
  Real line_2_is_re "Real part of complex number";
  Real line_2_vs_im "Imaginary part of complex number";
  Real line_2_vs_re "Real part of complex number";
  Modelica.Blocks.Interfaces.RealOutput rotorAngle "Generator rotor angle" annotation(
    Placement(transformation(extent = {{100, 60}, {120, 80}})));
  Modelica.Blocks.Interfaces.RealOutput speed "Generator rotor speed (per unit)" annotation(
    Placement(transformation(extent = {{100, 35}, {120, 55}})));
  Real transformer_P12;
  Real transformer_P21;
  Real transformer_Q12;
  Real transformer_Q21;
  Real transformer_ir_im "Imaginary part of complex number";
  Real transformer_ir_re "Real part of complex number";
  Real transformer_is_im "Imaginary part of complex number";
  Real transformer_is_re "Real part of complex number";
  Real transformer_vs_im "Imaginary part of complex number";
  Real transformer_vs_re "Real part of complex number";
  Modelica.Blocks.Interfaces.RealOutput voltage "Generator bus voltage" annotation(
    Placement(transformation(extent = {{100, 10}, {120, 30}})));
  parameter Real B1_P_0 = 1e6 "Initial active power";
  parameter Real B1_Q_0 = 0.0 "Initial reactive power";
  Real B1_S_b "System base power";
  parameter Real B1_V_b = 4e5 "Base voltage of the bus";
  parameter Real B1_angle_0 = 0.0 "Initial voltage angle";
  Real B1_fn "System frequency";
  parameter Real B1_v_0 = 1.0 "Initial voltage magnitude";
  parameter Real B2_P_0 = 1e6 "Initial active power";
  parameter Real B2_Q_0 = 0.0 "Initial reactive power";
  Real B2_S_b "System base power";
  parameter Real B2_V_b = 4e5 "Base voltage of the bus";
  parameter Real B2_angle_0 = 0.0 "Initial voltage angle";
  Real B2_fn "System frequency";
  parameter Real B2_v_0 = 1.0 "Initial voltage magnitude";
  parameter Real B3_P_0 = 1e6 "Initial active power";
  parameter Real B3_Q_0 = 0.0 "Initial reactive power";
  Real B3_S_b "System base power";
  parameter Real B3_V_b = 4e5 "Base voltage of the bus";
  parameter Real B3_angle_0 = 0.0 "Initial voltage angle";
  Real B3_fn "System frequency";
  parameter Real B3_v_0 = 1.0 "Initial voltage magnitude";
  Real G1_P_0 "Initial active power";
  Real G1_Q_0 "Initial reactive power";
  Real G1_S_b "System base power";
  parameter Real G1_V_b = 4e5 "Base voltage of the bus";
  parameter Real G1_angle_0 = 0.494677176989155 "Initial voltage angle";
  parameter Real G1_avr_K0 = 200.0 "regulator gain";
  parameter Real G1_avr_T1 = 1.0 "Regulator zero";
  parameter Real G1_avr_T2 = 1.0 "regulator pole";
  parameter Real G1_avr_Te = 1e-4 "Field circuit time constant";
  parameter Real G1_avr_Tr = 0.015 "Measurement time constant";
  Real G1_avr_limiter1_uMax "Upper limits of input signals";
  Real G1_avr_limiter1_uMin "Lower limits of input signals";
  parameter Real G1_avr_vfmax = 7.0;
  parameter Real G1_avr_vfmin = -6.4;
  Real G1_fn "System frequency";
  Real G1_machine_D "Damping coefficient";
  parameter Real G1_machine_M = 7.0 "Mechanical starting time, 2H [Ws/VA]";
  Real G1_machine_P_0 "Initial active power";
  Real G1_machine_Q_0 "Initial reactive power";
  Real G1_machine_S_b "System base power";
  parameter Real G1_machine_Sn = 2.22e9 "Power rating";
  parameter Real G1_machine_T1d0 = 8.0 "d-axis open circuit transient time constant";
  parameter Real G1_machine_T1q0 = 1.0 "q-axis open circuit transient time constant";
  parameter Real G1_machine_T2d0 = 0.03 "d-axis open circuit sub-transient time constant";
  parameter Real G1_machine_T2q0 = 0.07 "q-axis open circuit sub-transient time constant";
  parameter Real G1_machine_Taa = 0.0 "d-axis additional leakage time constant";
  Real G1_machine_V_b "Base voltage of the bus";
  parameter Real G1_machine_Vn = 4e5 "Voltage rating";
  Real G1_machine_angle_0 "Initial voltage angle";
  Real G1_machine_fn "System frequency";
  Real G1_machine_pm "Mechanical power [pu]";
  Real G1_machine_pm0 "Initial mechanical power [pu]";
  parameter Real G1_machine_ra = 0.003 "Armature resistance";
  Real G1_machine_v_0 "Initial voltage magnitude";
  Real G1_machine_vf0 "Initial field voltage [pu]";
  parameter Real G1_machine_x1d = 0.3 "d-axis transient reactance";
  parameter Real G1_machine_x1q = 0.65 "q-axis transient reactance";
  parameter Real G1_machine_x2d = 0.23 "d-axis sub-transient reactance";
  parameter Real G1_machine_x2q = 0.25 "q-axis sub-transient reactance";
  parameter Real G1_machine_xd = 1.81 "d-axis synchronous reactance";
  parameter Real G1_machine_xq = 1.76 "q-axis synchronous reactance";
  parameter Real G1_pss_Kw = 9.5 "Stabilizer gain [pu/pu]";
  parameter Real G1_pss_T1 = 0.154 "First stabilizer time constant";
  parameter Real G1_pss_T2 = 0.033 "Second stabilizer time constant";
  parameter Real G1_pss_T3 = 1.0 "Third stabilizer time constant";
  parameter Real G1_pss_T4 = 1.0 "Fourth stabilizer time constant";
  parameter Real G1_pss_Tw = 1.41 "Wash-out time constant";
  Real G1_pss_derivativeLag_K "Gain";
  Real G1_pss_derivativeLag_T "Time constant";
  Real G1_pss_derivativeLag_TF_a_1_ "Denominator coefficients of transfer function (e.g., 5*s+6 is specified as {5,6})";
  parameter Real G1_pss_derivativeLag_TF_a_2_ = 1.0 "Denominator coefficients of transfer function (e.g., 5*s+6 is specified as {5,6})";
  Real G1_pss_derivativeLag_TF_b_1_ "Numerator coefficients of transfer function (e.g., 2*s+3 is specified as {2,3})";
  parameter Real G1_pss_derivativeLag_TF_b_2_ = 0.0 "Numerator coefficients of transfer function (e.g., 2*s+3 is specified as {2,3})";
  Real G1_pss_derivativeLag_TF_x_start_1_ "Initial or guess values of states";
  Real G1_pss_derivativeLag_TF_y_start "Initial value of output (derivatives of y are zero up to nx-1-th derivative)";
  Real G1_pss_derivativeLag_par1_y "Value of Real output";
  parameter Real G1_pss_derivativeLag_x_start = 0.0 "Start value of state variable";
  parameter Real G1_pss_derivativeLag_y_start = 0.0 "Output start value";
  parameter Real G1_pss_imLeadLag_K = 1.0 "Gain";
  Real G1_pss_imLeadLag_T1 "Lead time constant";
  Real G1_pss_imLeadLag_T2 "Lag time constant";
  Real G1_pss_imLeadLag_TF_a_1_ "Denominator coefficients of transfer function (e.g., 5*s+6 is specified as {5,6})";
  parameter Real G1_pss_imLeadLag_TF_a_2_ = 1.0 "Denominator coefficients of transfer function (e.g., 5*s+6 is specified as {5,6})";
  Real G1_pss_imLeadLag_TF_b_1_ "Numerator coefficients of transfer function (e.g., 2*s+3 is specified as {2,3})";
  Real G1_pss_imLeadLag_TF_b_2_ "Numerator coefficients of transfer function (e.g., 2*s+3 is specified as {2,3})";
  Real G1_pss_imLeadLag_TF_x_start_1_ "Initial or guess values of states";
  Real G1_pss_imLeadLag_TF_y_start "Initial value of output (derivatives of y are zero up to nx-1-th derivative)";
  Real G1_pss_imLeadLag_par1_y "Value of Real output";
  Real G1_pss_imLeadLag_par2_y "Value of Real output";
  parameter Real G1_pss_imLeadLag_x_start = 0.0 "Start value of state variable";
  parameter Real G1_pss_imLeadLag_y_start = 0.0 "Output start value";
  parameter Real G1_pss_imLeadLag1_K = 1.0 "Gain";
  Real G1_pss_imLeadLag1_T1 "Lead time constant";
  Real G1_pss_imLeadLag1_T2 "Lag time constant";
  Real G1_pss_imLeadLag1_TF_a_1_ "Denominator coefficients of transfer function (e.g., 5*s+6 is specified as {5,6})";
  parameter Real G1_pss_imLeadLag1_TF_a_2_ = 1.0 "Denominator coefficients of transfer function (e.g., 5*s+6 is specified as {5,6})";
  Real G1_pss_imLeadLag1_TF_b_1_ "Numerator coefficients of transfer function (e.g., 2*s+3 is specified as {2,3})";
  Real G1_pss_imLeadLag1_TF_b_2_ "Numerator coefficients of transfer function (e.g., 2*s+3 is specified as {2,3})";
  Real G1_pss_imLeadLag1_TF_x_start_1_ "Initial or guess values of states";
  Real G1_pss_imLeadLag1_TF_y_start "Initial value of output (derivatives of y are zero up to nx-1-th derivative)";
  Real G1_pss_imLeadLag1_par1_y "Value of Real output";
  Real G1_pss_imLeadLag1_par2_y "Value of Real output";
  parameter Real G1_pss_imLeadLag1_x_start = 0.0 "Start value of state variable";
  parameter Real G1_pss_imLeadLag1_y_start = 0.0 "Output start value";
  Real G1_pss_limiter_uMax "Upper limits of input signals";
  Real G1_pss_limiter_uMin "Lower limits of input signals";
  parameter Real G1_pss_vsmax = 0.2 "Max stabilizer output signal";
  parameter Real G1_pss_vsmin = -0.2 "Min stabilizer output signal";
  parameter Real G1_v_0 = 1.0 "Initial voltage magnitude";
  parameter Real SysData_S_b = 2.22e9 "System base";
  parameter Real SysData_fn = 60.0 "System frequency";
  parameter Real fault_R = 0.0 "Resistance";
  parameter Real fault_X = 1e-5 "Reactance";
  parameter Real fault_t1 = 0.5 "Start time of the fault";
  parameter Real fault_t2 = 0.57 "End time of the fault";
  parameter Real infinite_bus_P_0 = 1e6 "Initial active power";
  parameter Real infinite_bus_Q_0 = 0.0 "Initial reactive power";
  Real infinite_bus_S_b "System base power";
  parameter Real infinite_bus_V_b = 4e5 "Base voltage of the bus";
  parameter Real infinite_bus_angle_0 = 0.0 "Initial voltage angle";
  Real infinite_bus_fn "System frequency";
  parameter Real infinite_bus_v_0 = 0.90081 "Initial voltage magnitude";
  parameter Real line_1_B = 0.0 "Shunt half susceptance";
  parameter Real line_1_G = 0.0 "Shunt half conductance";
  parameter Real line_1_R = 0.0 "Resistance";
  Real line_1_S_b "System base power";
  parameter Real line_1_X = 0.5 "Reactance";
  parameter Real line_1_t1 = 1e60;
  parameter Real line_1_t2 = 1e60;
  parameter Real line_2_B = 0.0 "Shunt half susceptance";
  parameter Real line_2_G = 0.0 "Shunt half conductance";
  parameter Real line_2_R = 0.0 "Resistance";
  Real line_2_S_b "System base power";
  parameter Real line_2_X = 0.93 "Reactance";
  parameter Real line_2_t1 = 0.57;
  parameter Real line_2_t2 = 100.0;
  Real transformer_S_b "System base power";
  parameter Real transformer_Sn = 2.22e9 "Power rating";
  parameter Real transformer_V_b = 4e5 "Sending end bus voltage";
  parameter Real transformer_Vn = 4e5 "Voltage rating";
  parameter Real transformer_m = 1.0 "Optional fixed tap ratio";
  parameter Real transformer_rT = 0.0 "Resistance(transformer base)";
  parameter Real transformer_xT = 0.15 "Reactance(transformer base)";
  Real B1_p_vi "Imaginary part of the voltage";
  Real B1_p_vr "Real part of the voltage";
  Real B1_v "Bus voltage magnitude";
  Real B2_p_vi "Imaginary part of the voltage";
  Real B2_p_vr "Real part of the voltage";
  Real B3_p_vi "Imaginary part of the voltage";
  Real B3_p_vr "Real part of the voltage";
  Real G1_avr_limiter1_u "Connector of Real input signal";
  Real G1_avr_limiter1_y "Connector of Real output signal";
  Real G1_machine_p_ii "Imaginary part of the current";
  Real G1_machine_p_ir "Real part of the current";
  Real G1_machine_p_vi "Imaginary part of the voltage";
  Real G1_machine_p_vr "Real part of the voltage";
  Real G1_machine_v "Generator terminal voltage [pu]";
  Real G1_machine_vf "Field voltage [pu]";
  Real G1_pss_derivativeLag_TF_u "Connector of Real input signal";
  Real G1_pss_derivativeLag_u "Connector of Real input signal";
  Real G1_pss_imLeadLag_TF_u "Connector of Real input signal";
  Real G1_pss_imLeadLag_u "Connector of Real input signal";
  Real G1_pss_imLeadLag1_TF_u "Connector of Real input signal";
  Real G1_pss_imLeadLag1_u "Connector of Real input signal";
  Real G1_pss_imLeadLag1_y "Connector of Real output signal";
  Real G1_pss_limiter_y "Connector of Real output signal";
  Real G1_pss_vSI "PSS input signal ";
  Real G1_pss_vs "PSS output signal";
  Real G1_pwPin_ii "Imaginary part of the current";
  Real G1_pwPin_ir "Real part of the current";
  Real G1_pwPin_vi "Imaginary part of the voltage";
  Real G1_pwPin_vr "Real part of the voltage";
  Real fault_p_vi "Imaginary part of the voltage";
  Real fault_p_vr "Real part of the voltage";
  Real line_1_n_ii "Imaginary part of the current";
  Real line_1_n_ir "Real part of the current";
  Real line_1_n_vi "Imaginary part of the voltage";
  Real line_1_n_vr "Real part of the voltage";
  Real line_1_p_ii "Imaginary part of the current";
  Real line_1_p_ir "Real part of the current";
  Real line_1_p_vi "Imaginary part of the voltage";
  Real line_1_p_vr "Real part of the voltage";
  Real line_1_vr_im "Imaginary part of complex number";
  Real line_1_vr_re "Real part of complex number";
  Real line_1_vs_im "Imaginary part of complex number";
  Real line_1_vs_re "Real part of complex number";
  Real line_2_n_ii "Imaginary part of the current";
  Real line_2_n_ir "Real part of the current";
  Real line_2_n_vi "Imaginary part of the voltage";
  Real line_2_n_vr "Real part of the voltage";
  Real line_2_p_ii "Imaginary part of the current";
  Real line_2_p_ir "Real part of the current";
  Real line_2_p_vi "Imaginary part of the voltage";
  Real line_2_p_vr "Real part of the voltage";
  Real line_2_vr_im "Imaginary part of complex number";
  Real line_2_vr_re "Real part of complex number";
  Real transformer_n_ii "Imaginary part of the current";
  Real transformer_n_ir "Real part of the current";
  Real transformer_n_vi "Imaginary part of the voltage";
  Real transformer_n_vr "Real part of the voltage";
  Real transformer_p_ii "Imaginary part of the current";
  Real transformer_p_ir "Real part of the current";
  Real transformer_p_vi "Imaginary part of the voltage";
  Real transformer_p_vr "Real part of the voltage";
  Real transformer_vr_im "Imaginary part of complex number";
  Real transformer_vr_re "Real part of complex number";
  Modelica_Blocks_Types_LimiterHomotopy G1_avr_limiter1_homotopyType "Simplified model for homotopy-based initialization";
  Modelica_Blocks_Types_Init G1_pss_derivativeLag_TF_initType "Type of initialization (1: no init, 2: steady state, 3: initial state, 4: initial output)";
  Modelica_Blocks_Types_Init G1_pss_imLeadLag_TF_initType "Type of initialization (1: no init, 2: steady state, 3: initial state, 4: initial output)";
  Modelica_Blocks_Types_Init G1_pss_imLeadLag1_TF_initType "Type of initialization (1: no init, 2: steady state, 3: initial state, 4: initial output)";
  Modelica_Blocks_Types_LimiterHomotopy G1_pss_limiter_homotopyType "Simplified model for homotopy-based initialization";
  Integer line_1_opening;
  Integer line_2_opening;
  parameter Boolean B1_displayPF = false "Display power flow:";
  Boolean B1_enableP_0 "Enable P_0 in parameter list";
  Boolean B1_enableQ_0 "Enable Q_0 in parameter list";
  Boolean B1_enableS_b "Enable S_b in parameter list";
  Boolean B1_enableV_b "Enable V_b in parameter list";
  Boolean B1_enableangle_0 "Enable angle_0 in parameter list";
  Boolean B1_enabledisplayPF "Enable displayPF in parameter list";
  Boolean B1_enablefn "Enable fn in parameter list";
  Boolean B1_enablev_0 "Enable v_0 in parameter list";
  parameter Boolean B2_displayPF = false "Display power flow:";
  Boolean B2_enableP_0 "Enable P_0 in parameter list";
  Boolean B2_enableQ_0 "Enable Q_0 in parameter list";
  Boolean B2_enableS_b "Enable S_b in parameter list";
  Boolean B2_enableV_b "Enable V_b in parameter list";
  Boolean B2_enableangle_0 "Enable angle_0 in parameter list";
  Boolean B2_enabledisplayPF "Enable displayPF in parameter list";
  Boolean B2_enablefn "Enable fn in parameter list";
  Boolean B2_enablev_0 "Enable v_0 in parameter list";
  parameter Boolean B3_displayPF = false "Display power flow:";
  Boolean B3_enableP_0 "Enable P_0 in parameter list";
  Boolean B3_enableQ_0 "Enable Q_0 in parameter list";
  Boolean B3_enableS_b "Enable S_b in parameter list";
  Boolean B3_enableV_b "Enable V_b in parameter list";
  Boolean B3_enableangle_0 "Enable angle_0 in parameter list";
  Boolean B3_enabledisplayPF "Enable displayPF in parameter list";
  Boolean B3_enablefn "Enable fn in parameter list";
  Boolean B3_enablev_0 "Enable v_0 in parameter list";
  Boolean G1_avr_limiter1_strict "= true, if strict limits with noEvent(..)";
  parameter Boolean G1_displayPF = false "Display power flow:";
  Boolean G1_enableP_0 "Enable P_0 in parameter list";
  Boolean G1_enableQ_0 "Enable Q_0 in parameter list";
  Boolean G1_enableS_b "Enable S_b in parameter list";
  Boolean G1_enableV_b "Enable V_b in parameter list";
  Boolean G1_enableangle_0 "Enable angle_0 in parameter list";
  Boolean G1_enabledisplayPF "Enable displayPF in parameter list";
  Boolean G1_enablefn "Enable fn in parameter list";
  Boolean G1_enablev_0 "Enable v_0 in parameter list";
  parameter Boolean G1_machine_displayPF = false "Display power flow:";
  Boolean G1_machine_enableP_0 "Enable P_0 in parameter list";
  Boolean G1_machine_enableQ_0 "Enable Q_0 in parameter list";
  Boolean G1_machine_enableS_b "Enable S_b in parameter list";
  Boolean G1_machine_enableV_b "Enable V_b in parameter list";
  Boolean G1_machine_enableangle_0 "Enable angle_0 in parameter list";
  Boolean G1_machine_enabledisplayPF "Enable displayPF in parameter list";
  Boolean G1_machine_enablefn "Enable fn in parameter list";
  Boolean G1_machine_enablev_0 "Enable v_0 in parameter list";
  Boolean G1_pss_limiter_strict "= true, if strict limits with noEvent(..)";
  parameter Boolean infinite_bus_displayPF = false "Display power flow:";
  Boolean infinite_bus_enableP_0 "Enable P_0 in parameter list";
  Boolean infinite_bus_enableQ_0 "Enable Q_0 in parameter list";
  Boolean infinite_bus_enableS_b "Enable S_b in parameter list";
  Boolean infinite_bus_enableV_b "Enable V_b in parameter list";
  Boolean infinite_bus_enableangle_0 "Enable angle_0 in parameter list";
  Boolean infinite_bus_enabledisplayPF "Enable displayPF in parameter list";
  Boolean infinite_bus_enablefn "Enable fn in parameter list";
  Boolean infinite_bus_enablev_0 "Enable v_0 in parameter list";
  parameter Boolean line_1_displayPF = false "Display power flow results:";
  parameter Boolean line_2_displayPF = false "Display power flow results:";
  parameter Boolean transformer_displayPF = false "Display power flow results:";
protected
  FMI2ModelExchange fmi2me = FMI2ModelExchange(logLevel, fmuWorkingDir, "OpenIPSL_SMIB_FMU", debugLogging);
  constant Integer numberOfContinuousStates = 12;
  Real fmi_x[numberOfContinuousStates] "States";
  Real fmi_x_new[numberOfContinuousStates](each fixed = true) "New States";
  constant Integer numberOfEventIndicators = 9;
  Real fmi_z[numberOfEventIndicators] "Events Indicators";
  Boolean fmi_z_positive[numberOfEventIndicators](each fixed = true);
  parameter Real flowStartTime(fixed = false);
  Real flowTime;
  parameter Real flowEnterInitialization(fixed = false);
  parameter Real flowInitialized(fixed = false);
  parameter Real flowParamsStart(fixed = false);
  parameter Real flowInitInputs(fixed = false);
  Real flowStatesInputs;
  Boolean callEventUpdate;
  Boolean newStatesAvailable(fixed = true);
  Real triggerDSSEvent;
  Real nextEventTime(fixed = true);
initial equation
  fmi_x = fmi2Functions.fmi2GetContinuousStates(fmi2me, numberOfContinuousStates, flowParamsStart + flowInitialized);
initial algorithm
  flowParamsStart := 1;
  flowInitInputs := 1;
  flowStartTime := fmi2Functions.fmi2SetupExperiment(fmi2me, false, 0.0, time, false, 0.0, flowParamsStart + flowInitInputs);
  flowEnterInitialization := fmi2Functions.fmi2EnterInitialization(fmi2me, flowParamsStart + flowInitInputs + flowStartTime);
  flowInitialized := fmi2Functions.fmi2ExitInitialization(fmi2me, flowParamsStart + flowInitInputs + flowStartTime + flowEnterInitialization);
  flowParamsStart := fmi2Functions.fmi2SetRealParameter(fmi2me, {103.0, 104.0, 106.0, 107.0, 109.0, 110.0, 111.0, 113.0, 114.0, 116.0, 117.0, 118.0, 120.0, 121.0, 123.0, 127.0, 128.0, 129.0, 130.0, 131.0, 132.0, 133.0, 137.0, 138.0, 149.0, 156.0, 157.0, 158.0, 159.0, 160.0, 161.0, 166.0, 186.0, 195.0, 196.0, 197.0, 198.0, 199.0, 200.0, 202.0, 203.0, 204.0, 205.0, 206.0, 207.0, 212.0, 215.0, 223.0, 224.0, 225.0, 230.0, 241.0, 242.0, 243.0, 248.0, 259.0, 260.0, 263.0, 264.0, 265.0, 267.0, 268.0, 269.0, 270.0, 271.0, 272.0, 273.0, 274.0, 276.0, 277.0, 279.0, 280.0, 281.0, 282.0, 284.0, 289.0, 290.0, 291.0, 292.0, 293.0, 295.0, 300.0, 301.0, 303.0, 304.0, 305.0, 308.0, 310.0, 312.0}, {B1_P_0, B1_Q_0, B1_V_b, B1_angle_0, B1_v_0, B2_P_0, B2_Q_0, B2_V_b, B2_angle_0, B2_v_0, B3_P_0, B3_Q_0, B3_V_b, B3_angle_0, B3_v_0, G1_V_b, G1_angle_0, G1_avr_K0, G1_avr_T1, G1_avr_T2, G1_avr_Te, G1_avr_Tr, G1_avr_vfmax, G1_avr_vfmin, G1_machine_M, G1_machine_Sn, G1_machine_T1d0, G1_machine_T1q0, G1_machine_T2d0, G1_machine_T2q0, G1_machine_Taa, G1_machine_Vn, G1_machine_ra, G1_machine_x1d, G1_machine_x1q, G1_machine_x2d, G1_machine_x2q, G1_machine_xd, G1_machine_xq, G1_pss_Kw, G1_pss_T1, G1_pss_T2, G1_pss_T3, G1_pss_T4, G1_pss_Tw, G1_pss_derivativeLag_TF_a_2_, G1_pss_derivativeLag_TF_b_2_, G1_pss_derivativeLag_x_start, G1_pss_derivativeLag_y_start, G1_pss_imLeadLag_K, G1_pss_imLeadLag_TF_a_2_, G1_pss_imLeadLag_x_start, G1_pss_imLeadLag_y_start, G1_pss_imLeadLag1_K, G1_pss_imLeadLag1_TF_a_2_, G1_pss_imLeadLag1_x_start, G1_pss_imLeadLag1_y_start, G1_pss_vsmax, G1_pss_vsmin, G1_v_0, SysData_S_b, SysData_fn, fault_R, fault_X, fault_t1, fault_t2, infinite_bus_P_0, infinite_bus_Q_0, infinite_bus_V_b, infinite_bus_angle_0, infinite_bus_v_0, line_1_B, line_1_G, line_1_R, line_1_X, line_1_t1, line_1_t2, line_2_B, line_2_G, line_2_R, line_2_X, line_2_t1, line_2_t2, transformer_Sn, transformer_V_b, transformer_Vn, transformer_m, transformer_rT, transformer_xT});
  flowParamsStart := fmi2Functions.fmi2SetBooleanParameter(fmi2me, {0.0, 9.0, 18.0, 28.0, 37.0, 48.0, 57.0, 58.0, 59.0}, {B1_displayPF, B2_displayPF, B3_displayPF, G1_displayPF, G1_machine_displayPF, infinite_bus_displayPF, line_1_displayPF, line_2_displayPF, transformer_displayPF});
initial equation

algorithm
  flowTime := if not initial() then fmi2Functions.fmi2SetTime(fmi2me, time, flowInitialized) else time;
/* algorithm section ensures that inputs to fmi (if any) are set directly after the new time is set */
equation
  flowStatesInputs = fmi2Functions.fmi2SetContinuousStates(fmi2me, fmi_x, flowParamsStart + flowTime);
  der(fmi_x) = fmi2Functions.fmi2GetDerivatives(fmi2me, numberOfContinuousStates, flowStatesInputs);
  fmi_z = fmi2Functions.fmi2GetEventIndicators(fmi2me, numberOfEventIndicators, flowStatesInputs);
  for i in 1:size(fmi_z, 1) loop
    fmi_z_positive[i] = if not terminal() then fmi_z[i] > 0 else pre(fmi_z_positive[i]);
  end for;
  triggerDSSEvent = noEvent(if callEventUpdate then flowStatesInputs + 1.0 else flowStatesInputs - 1.0);
  {G1_avr_vf1, G1_avr_vm, G1_avr_vr, G1_machine_delta, G1_machine_e1d, G1_machine_e1q, G1_machine_e2d, G1_machine_e2q, G1_machine_w, G1_pss_derivativeLag_TF_x_scaled_1_, G1_pss_imLeadLag_TF_x_scaled_1_, G1_pss_imLeadLag1_TF_x_scaled_1_, der_G1_avr_vf1_, der_G1_avr_vm_, der_G1_avr_vr_, der_G1_machine_delta_, der_G1_machine_e1d_, der_G1_machine_e1q_, der_G1_machine_e2d_, der_G1_machine_e2q_, der_G1_machine_w_, der_G1_pss_derivativeLag_TF_x_scaled_1__, der_G1_pss_imLeadLag_TF_x_scaled_1__, der_G1_pss_imLeadLag1_TF_x_scaled_1__, B1_angle, B1_angleDisplay, B1_p_ii, B1_p_ir, B2_angle, B2_angleDisplay, B2_p_ii, B2_p_ir, B2_v, B3_angle, B3_angleDisplay, B3_p_ii, B3_p_ir, B3_v, G1_P, G1_Q, G1_avr_v, G1_avr_vf, G1_avr_vf0, G1_avr_vs, G1_machine_P, G1_machine_Q, G1_machine_anglev, G1_machine_id, G1_machine_iq, G1_machine_vd, G1_machine_vq, G1_pss_derivativeLag_TF_x_1_, G1_pss_derivativeLag_TF_y, G1_pss_derivativeLag_y, G1_pss_imLeadLag_TF_x_1_, G1_pss_imLeadLag_TF_y, G1_pss_imLeadLag_y, G1_pss_imLeadLag1_TF_x_1_, G1_pss_imLeadLag1_TF_y, G1_pss_limiter_u, fault_p_ii, fault_p_ir, infinite_bus_P, infinite_bus_Q, infinite_bus_p_ii, infinite_bus_p_ir, infinite_bus_p_vi, infinite_bus_p_vr, line_1_P12, line_1_P21, line_1_Q12, line_1_Q21, line_1_ir_im, line_1_ir_re, line_1_is_im, line_1_is_re, line_2_P12, line_2_P21, line_2_Q12, line_2_Q21, line_2_ir_im, line_2_ir_re, line_2_is_im, line_2_is_re, line_2_vs_im, line_2_vs_re, rotorAngle, speed, transformer_P12, transformer_P21, transformer_Q12, transformer_Q21, transformer_ir_im, transformer_ir_re, transformer_is_im, transformer_is_re, transformer_vs_im, transformer_vs_re, voltage, B1_S_b, B1_fn, B2_S_b, B2_fn, B3_S_b, B3_fn, G1_P_0, G1_Q_0, G1_S_b, G1_avr_limiter1_uMax, G1_avr_limiter1_uMin, G1_fn, G1_machine_D, G1_machine_P_0, G1_machine_Q_0, G1_machine_S_b, G1_machine_V_b, G1_machine_angle_0, G1_machine_fn, G1_machine_pm, G1_machine_pm0, G1_machine_v_0, G1_machine_vf0, G1_pss_derivativeLag_K, G1_pss_derivativeLag_T, G1_pss_derivativeLag_TF_a_1_, G1_pss_derivativeLag_TF_b_1_, G1_pss_derivativeLag_TF_x_start_1_, G1_pss_derivativeLag_TF_y_start, G1_pss_derivativeLag_par1_y, G1_pss_imLeadLag_T1, G1_pss_imLeadLag_T2, G1_pss_imLeadLag_TF_a_1_, G1_pss_imLeadLag_TF_b_1_, G1_pss_imLeadLag_TF_b_2_, G1_pss_imLeadLag_TF_x_start_1_, G1_pss_imLeadLag_TF_y_start, G1_pss_imLeadLag_par1_y, G1_pss_imLeadLag_par2_y, G1_pss_imLeadLag1_T1, G1_pss_imLeadLag1_T2, G1_pss_imLeadLag1_TF_a_1_, G1_pss_imLeadLag1_TF_b_1_, G1_pss_imLeadLag1_TF_b_2_, G1_pss_imLeadLag1_TF_x_start_1_, G1_pss_imLeadLag1_TF_y_start, G1_pss_imLeadLag1_par1_y, G1_pss_imLeadLag1_par2_y, G1_pss_limiter_uMax, G1_pss_limiter_uMin, infinite_bus_S_b, infinite_bus_fn, line_1_S_b, line_2_S_b, transformer_S_b, B1_p_vi, B1_p_vr, B1_v, B2_p_vi, B2_p_vr, B3_p_vi, B3_p_vr, G1_avr_limiter1_u, G1_avr_limiter1_y, G1_machine_p_ii, G1_machine_p_ir, G1_machine_p_vi, G1_machine_p_vr, G1_machine_v, G1_machine_vf, G1_pss_derivativeLag_TF_u, G1_pss_derivativeLag_u, G1_pss_imLeadLag_TF_u, G1_pss_imLeadLag_u, G1_pss_imLeadLag1_TF_u, G1_pss_imLeadLag1_u, G1_pss_imLeadLag1_y, G1_pss_limiter_y, G1_pss_vSI, G1_pss_vs, G1_pwPin_ii, G1_pwPin_ir, G1_pwPin_vi, G1_pwPin_vr, fault_p_vi, fault_p_vr, line_1_n_ii, line_1_n_ir, line_1_n_vi, line_1_n_vr, line_1_p_ii, line_1_p_ir, line_1_p_vi, line_1_p_vr, line_1_vr_im, line_1_vr_re, line_1_vs_im, line_1_vs_re, line_2_n_ii, line_2_n_ir, line_2_n_vi, line_2_n_vr, line_2_p_ii, line_2_p_ir, line_2_p_vi, line_2_p_vr, line_2_vr_im, line_2_vr_re, transformer_n_ii, transformer_n_ir, transformer_n_vi, transformer_n_vr, transformer_p_ii, transformer_p_ir, transformer_p_vi, transformer_p_vr, transformer_vr_im, transformer_vr_re} = fmi2Functions.fmi2GetReal(fmi2me, {0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0, 22.0, 23.0, 26.0, 27.0, 28.0, 29.0, 30.0, 31.0, 32.0, 33.0, 34.0, 35.0, 36.0, 37.0, 38.0, 39.0, 40.0, 41.0, 42.0, 43.0, 44.0, 45.0, 46.0, 47.0, 48.0, 49.0, 50.0, 52.0, 54.0, 55.0, 56.0, 57.0, 58.0, 59.0, 60.0, 61.0, 62.0, 63.0, 64.0, 65.0, 66.0, 67.0, 68.0, 69.0, 70.0, 71.0, 72.0, 73.0, 74.0, 75.0, 76.0, 77.0, 78.0, 79.0, 80.0, 81.0, 82.0, 83.0, 84.0, 85.0, 86.0, 87.0, 88.0, 89.0, 90.0, 91.0, 92.0, 93.0, 94.0, 95.0, 96.0, 97.0, 98.0, 99.0, 100.0, 101.0, 102.0, 105.0, 108.0, 112.0, 115.0, 119.0, 122.0, 124.0, 125.0, 126.0, 134.0, 135.0, 140.0, 141.0, 150.0, 151.0, 155.0, 163.0, 170.0, 176.0, 182.0, 183.0, 187.0, 189.0, 208.0, 210.0, 211.0, 214.0, 219.0, 220.0, 222.0, 226.0, 227.0, 229.0, 232.0, 233.0, 237.0, 238.0, 239.0, 240.0, 244.0, 245.0, 247.0, 250.0, 251.0, 255.0, 256.0, 257.0, 258.0, 261.0, 262.0, 275.0, 278.0, 283.0, 294.0, 302.0, 100.0, 101.0, 102.0, 88.0, 89.0, 70.0, 71.0, 0.0, 43.0, 326.0, 327.0, 100.0, 101.0, 102.0, 43.0, 8.0, 8.0, 57.0, 57.0, 60.0, 60.0, 63.0, 45.0, 8.0, 45.0, 343.0, 344.0, 100.0, 101.0, 88.0, 89.0, 76.0, 77.0, 70.0, 71.0, 78.0, 79.0, 88.0, 89.0, 70.0, 71.0, 88.0, 89.0, 84.0, 85.0, 70.0, 71.0, 86.0, 87.0, 88.0, 89.0, 70.0, 71.0, 96.0, 97.0, 88.0, 89.0, 98.0, 99.0, 100.0, 101.0, 88.0, 89.0}, flowStatesInputs);
  {line_1_opening, line_2_opening} = fmi2Functions.fmi2GetInteger(fmi2me, {14.0, 15.0}, flowStatesInputs);
  {B1_enableP_0, B1_enableQ_0, B1_enableS_b, B1_enableV_b, B1_enableangle_0, B1_enabledisplayPF, B1_enablefn, B1_enablev_0, B2_enableP_0, B2_enableQ_0, B2_enableS_b, B2_enableV_b, B2_enableangle_0, B2_enabledisplayPF, B2_enablefn, B2_enablev_0, B3_enableP_0, B3_enableQ_0, B3_enableS_b, B3_enableV_b, B3_enableangle_0, B3_enabledisplayPF, B3_enablefn, B3_enablev_0, G1_avr_limiter1_strict, G1_enableP_0, G1_enableQ_0, G1_enableS_b, G1_enableV_b, G1_enableangle_0, G1_enabledisplayPF, G1_enablefn, G1_enablev_0, G1_machine_enableP_0, G1_machine_enableQ_0, G1_machine_enableS_b, G1_machine_enableV_b, G1_machine_enableangle_0, G1_machine_enabledisplayPF, G1_machine_enablefn, G1_machine_enablev_0, G1_pss_limiter_strict, infinite_bus_enableP_0, infinite_bus_enableQ_0, infinite_bus_enableS_b, infinite_bus_enableV_b, infinite_bus_enableangle_0, infinite_bus_enabledisplayPF, infinite_bus_enablefn, infinite_bus_enablev_0} = fmi2Functions.fmi2GetBoolean(fmi2me, {1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 19.0, 20.0, 21.0, 22.0, 23.0, 24.0, 25.0, 26.0, 27.0, 29.0, 30.0, 31.0, 32.0, 33.0, 34.0, 35.0, 36.0, 38.0, 39.0, 40.0, 41.0, 42.0, 43.0, 44.0, 45.0, 46.0, 49.0, 50.0, 51.0, 52.0, 53.0, 54.0, 55.0, 56.0}, flowStatesInputs);
  {G1_avr_limiter1_homotopyType} = map_Modelica_Blocks_Types_LimiterHomotopy_from_integers(fmi2Functions.fmi2GetInteger(fmi2me, {0.0}, flowStatesInputs));
  {G1_pss_derivativeLag_TF_initType} = map_Modelica_Blocks_Types_Init_from_integers(fmi2Functions.fmi2GetInteger(fmi2me, {1.0}, flowStatesInputs));
  {G1_pss_imLeadLag_TF_initType} = map_Modelica_Blocks_Types_Init_from_integers(fmi2Functions.fmi2GetInteger(fmi2me, {5.0}, flowStatesInputs));
  {G1_pss_imLeadLag1_TF_initType} = map_Modelica_Blocks_Types_Init_from_integers(fmi2Functions.fmi2GetInteger(fmi2me, {9.0}, flowStatesInputs));
  {G1_pss_limiter_homotopyType} = map_Modelica_Blocks_Types_LimiterHomotopy_from_integers(fmi2Functions.fmi2GetInteger(fmi2me, {13.0}, flowStatesInputs));
  callEventUpdate = fmi2Functions.fmi2CompletedIntegratorStep(fmi2me, flowStatesInputs + flowTime);
algorithm
  when {change(fmi_z_positive[9]) or change(fmi_z_positive[8]) or change(fmi_z_positive[7]) or change(fmi_z_positive[6]) or change(fmi_z_positive[5]) or change(fmi_z_positive[4]) or change(fmi_z_positive[3]) or change(fmi_z_positive[2]) or change(fmi_z_positive[1]), triggerDSSEvent > flowStatesInputs, pre(nextEventTime) < time, terminal()} then
    fmi2Functions.fmi2StartEventUpdate(fmi2me);
    newStatesAvailable := fmi2Functions.fmi2EndEventUpdate(fmi2me);
    nextEventTime := fmi2Functions.fmi2nextEventTime(fmi2me, flowStatesInputs);
    if newStatesAvailable then
      fmi_x_new := fmi2Functions.fmi2GetContinuousStates(fmi2me, numberOfContinuousStates, flowStatesInputs);
      reinit(fmi_x[12], fmi_x_new[12]);
      reinit(fmi_x[11], fmi_x_new[11]);
      reinit(fmi_x[10], fmi_x_new[10]);
      reinit(fmi_x[9], fmi_x_new[9]);
      reinit(fmi_x[8], fmi_x_new[8]);
      reinit(fmi_x[7], fmi_x_new[7]);
      reinit(fmi_x[6], fmi_x_new[6]);
      reinit(fmi_x[5], fmi_x_new[5]);
      reinit(fmi_x[4], fmi_x_new[4]);
      reinit(fmi_x[3], fmi_x_new[3]);
      reinit(fmi_x[2], fmi_x_new[2]);
      reinit(fmi_x[1], fmi_x_new[1]);
    end if;
  end when;
protected
  class FMI2ModelExchange
    extends ExternalObject;

    function constructor
      input Integer logLevel;
      input String workingDirectory;
      input String instanceName;
      input Boolean debugLogging;
      output FMI2ModelExchange fmi2me;
    
      external "C" fmi2me = FMI2ModelExchangeConstructor_OMC(logLevel, workingDirectory, instanceName, debugLogging) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end constructor;

    function destructor
      input FMI2ModelExchange fmi2me;
    
      external "C" FMI2ModelExchangeDestructor_OMC(fmi2me) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end destructor;
  end FMI2ModelExchange;

  function map_Modelica_Blocks_Types_Init_from_integer
    input Integer i;
    output Modelica_Blocks_Types_Init outType;
  algorithm
    if i == 1 then
      outType := Modelica_Blocks_Types_Init.NoInit;
    elseif i == 2 then
      outType := Modelica_Blocks_Types_Init.SteadyState;
    elseif i == 3 then
      outType := Modelica_Blocks_Types_Init.InitialState;
    elseif i == 4 then
      outType := Modelica_Blocks_Types_Init.InitialOutput;
    end if;
  end map_Modelica_Blocks_Types_Init_from_integer;

  function map_Modelica_Blocks_Types_LimiterHomotopy_from_integer
    input Integer i;
    output Modelica_Blocks_Types_LimiterHomotopy outType;
  algorithm
    if i == 1 then
      outType := Modelica_Blocks_Types_LimiterHomotopy.NoHomotopy;
    elseif i == 2 then
      outType := Modelica_Blocks_Types_LimiterHomotopy.Linear;
    elseif i == 3 then
      outType := Modelica_Blocks_Types_LimiterHomotopy.UpperLimit;
    elseif i == 4 then
      outType := Modelica_Blocks_Types_LimiterHomotopy.LowerLimit;
    end if;
  end map_Modelica_Blocks_Types_LimiterHomotopy_from_integer;

  function map_Modelica_Blocks_Types_Init_from_integers
    input Integer fromInt[size(fromInt, 1)];
    output Modelica_Blocks_Types_Init toEnum[size(fromInt, 1)];
  protected
    Integer n = size(fromInt, 1);
  algorithm
    for i in 1:n loop
      toEnum[i] := map_Modelica_Blocks_Types_Init_from_integer(fromInt[i]);
    end for;
  end map_Modelica_Blocks_Types_Init_from_integers;

  function map_Modelica_Blocks_Types_LimiterHomotopy_from_integers
    input Integer fromInt[size(fromInt, 1)];
    output Modelica_Blocks_Types_LimiterHomotopy toEnum[size(fromInt, 1)];
  protected
    Integer n = size(fromInt, 1);
  algorithm
    for i in 1:n loop
      toEnum[i] := map_Modelica_Blocks_Types_LimiterHomotopy_from_integer(fromInt[i]);
    end for;
  end map_Modelica_Blocks_Types_LimiterHomotopy_from_integers;

  package fmi2Functions
    function fmi2SetupExperiment
      input FMI2ModelExchange fmi2me;
      input Boolean inToleranceDefined;
      input Real inTolerance;
      input Real inStartTime;
      input Boolean inStopTimeDefined;
      input Real inStopTime;
      input Real inFlow;
      output Real outFlow = inFlow;
    
      external "C" fmi2SetupExperiment_OMC(fmi2me, inToleranceDefined, inTolerance, inStartTime, inStopTimeDefined, inStopTime) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2SetupExperiment;

    function fmi2SetTime
      input FMI2ModelExchange fmi2me;
      input Real inTime;
      input Real inFlow;
      output Real outFlow = inFlow;
    
      external "C" fmi2SetTime_OMC(fmi2me, inTime) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2SetTime;

    function fmi2EnterInitialization
      input FMI2ModelExchange fmi2me;
      input Real inFlowVariable;
      output Real outFlowVariable = inFlowVariable;
    
      external "C" fmi2EnterInitializationModel_OMC(fmi2me) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2EnterInitialization;

    function fmi2ExitInitialization
      input FMI2ModelExchange fmi2me;
      input Real inFlowVariable;
      output Real outFlowVariable = inFlowVariable;
    
      external "C" fmi2ExitInitializationModel_OMC(fmi2me) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2ExitInitialization;

    function fmi2GetContinuousStates
      input FMI2ModelExchange fmi2me;
      input Integer numberOfContinuousStates;
      input Real inFlowParams;
      output Real fmi_x[numberOfContinuousStates];
    
      external "C" fmi2GetContinuousStates_OMC(fmi2me, numberOfContinuousStates, inFlowParams, fmi_x) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2GetContinuousStates;

    function fmi2SetContinuousStates
      input FMI2ModelExchange fmi2me;
      input Real fmi_x[:];
      input Real inFlowParams;
      output Real outFlowStates;
    
      external "C" outFlowStates = fmi2SetContinuousStates_OMC(fmi2me, size(fmi_x, 1), inFlowParams, fmi_x) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2SetContinuousStates;

    function fmi2GetDerivatives
      input FMI2ModelExchange fmi2me;
      input Integer numberOfContinuousStates;
      input Real inFlowStates;
      output Real fmi_x[numberOfContinuousStates];
    
      external "C" fmi2GetDerivatives_OMC(fmi2me, numberOfContinuousStates, inFlowStates, fmi_x) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2GetDerivatives;

    function fmi2GetEventIndicators
      input FMI2ModelExchange fmi2me;
      input Integer numberOfEventIndicators;
      input Real inFlowStates;
      output Real fmi_z[numberOfEventIndicators];
    
      external "C" fmi2GetEventIndicators_OMC(fmi2me, numberOfEventIndicators, inFlowStates, fmi_z) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2GetEventIndicators;

    function fmi2GetReal
      input FMI2ModelExchange fmi2me;
      input Real realValuesReferences[:];
      input Real inFlowStatesInput;
      output Real realValues[size(realValuesReferences, 1)];
    
      external "C" fmi2GetReal_OMC(fmi2me, size(realValuesReferences, 1), realValuesReferences, inFlowStatesInput, realValues) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2GetReal;

    function fmi2SetReal
      input FMI2ModelExchange fmi2me;
      input Real realValueReferences[:];
      input Real realValues[size(realValueReferences, 1)];
      output Real outValues[size(realValueReferences, 1)] = realValues;
    
      external "C" fmi2SetReal_OMC(fmi2me, size(realValueReferences, 1), realValueReferences, realValues) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2SetReal;

    function fmi2SetRealParameter
      input FMI2ModelExchange fmi2me;
      input Real realValueReferences[:];
      input Real realValues[size(realValueReferences, 1)];
      output Real out_Value = 1;
    
      external "C" fmi2SetReal_OMC(fmi2me, size(realValueReferences, 1), realValueReferences, realValues) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2SetRealParameter;

    function fmi2GetInteger
      input FMI2ModelExchange fmi2me;
      input Real integerValueReferences[:];
      input Real inFlowStatesInput;
      output Integer integerValues[size(integerValueReferences, 1)];
    
      external "C" fmi2GetInteger_OMC(fmi2me, size(integerValueReferences, 1), integerValueReferences, inFlowStatesInput, integerValues) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2GetInteger;

    function fmi2SetInteger
      input FMI2ModelExchange fmi2me;
      input Real integerValuesReferences[:];
      input Integer integerValues[size(integerValuesReferences, 1)];
      output Integer outValues[size(integerValuesReferences, 1)] = integerValues;
    
      external "C" fmi2SetInteger_OMC(fmi2me, size(integerValuesReferences, 1), integerValuesReferences, integerValues) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2SetInteger;

    function fmi2SetIntegerParameter
      input FMI2ModelExchange fmi2me;
      input Real integerValuesReferences[:];
      input Integer integerValues[size(integerValuesReferences, 1)];
      output Real out_Value = 1;
    
      external "C" fmi2SetInteger_OMC(fmi2me, size(integerValuesReferences, 1), integerValuesReferences, integerValues) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2SetIntegerParameter;

    function fmi2GetBoolean
      input FMI2ModelExchange fmi2me;
      input Real booleanValuesReferences[:];
      input Real inFlowStatesInput;
      output Boolean booleanValues[size(booleanValuesReferences, 1)];
    
      external "C" fmi2GetBoolean_OMC(fmi2me, size(booleanValuesReferences, 1), booleanValuesReferences, inFlowStatesInput, booleanValues) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2GetBoolean;

    function fmi2SetBoolean
      input FMI2ModelExchange fmi2me;
      input Real booleanValueReferences[:];
      input Boolean booleanValues[size(booleanValueReferences, 1)];
      output Boolean outValues[size(booleanValueReferences, 1)] = booleanValues;
    
      external "C" fmi2SetBoolean_OMC(fmi2me, size(booleanValueReferences, 1), booleanValueReferences, booleanValues) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2SetBoolean;

    function fmi2SetBooleanParameter
      input FMI2ModelExchange fmi2me;
      input Real booleanValueReferences[:];
      input Boolean booleanValues[size(booleanValueReferences, 1)];
      output Real out_Value = 1;
    
      external "C" fmi2SetBoolean_OMC(fmi2me, size(booleanValueReferences, 1), booleanValueReferences, booleanValues) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2SetBooleanParameter;

    function fmi2GetString
      input FMI2ModelExchange fmi2me;
      input Real stringValuesReferences[:];
      input Real inFlowStatesInput;
      output String stringValues[size(stringValuesReferences, 1)];
    
      external "C" fmi2GetString_OMC(fmi2me, size(stringValuesReferences, 1), stringValuesReferences, inFlowStatesInput, stringValues) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2GetString;

    function fmi2SetString
      input FMI2ModelExchange fmi2me;
      input Real stringValueReferences[:];
      input String stringValues[size(stringValueReferences, 1)];
      output String outValues[size(stringValueReferences, 1)] = stringValues;
    
      external "C" fmi2SetString_OMC(fmi2me, size(stringValueReferences, 1), stringValueReferences, stringValues) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2SetString;

    function fmi2SetStringParameter
      input FMI2ModelExchange fmi2me;
      input Real stringValueReferences[:];
      input String stringValues[size(stringValueReferences, 1)];
      output Real out_Value = 1;
    
      external "C" fmi2SetString_OMC(fmi2me, size(stringValueReferences, 1), stringValueReferences, stringValues) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2SetStringParameter;

    function fmi2StartEventUpdate
      input FMI2ModelExchange fmi2me;
    
      external "C" fmi2StartEventUpdate_OMC(fmi2me) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2StartEventUpdate;

    function fmi2EndEventUpdate
      input FMI2ModelExchange fmi2me;
      output Boolean outNewStatesAvailable;
    
      external "C" outNewStatesAvailable = fmi2EndEventUpdate_OMC(fmi2me) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2EndEventUpdate;

    function fmi2nextEventTime
      input FMI2ModelExchange fmi2me;
      input Real inFlowStates;
      output Real outNewnextTime;
    
      external "C" outNewnextTime = fmi2nextEventTime_OMC(fmi2me, inFlowStates) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2nextEventTime;

    function fmi2CompletedIntegratorStep
      input FMI2ModelExchange fmi2me;
      input Real inFlowStates;
      output Boolean outCallEventUpdate;
    
      external "C" outCallEventUpdate = fmi2CompletedIntegratorStep_OMC(fmi2me, inFlowStates) annotation(
        Library = {"/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libOpenModelicaFMIRuntimeC.a", "/Users/USER/Developer/om-macos-build/fmi-repair-20261101-01/install-test/lib/omc/libfmilib.a"});
    end fmi2CompletedIntegratorStep;
  end fmi2Functions;
  annotation(
    Icon(graphics = {Rectangle(extent = {{-100, 100}, {100, -100}}, lineColor = {0, 0, 0}, fillColor = {240, 240, 240}, fillPattern = FillPattern.Solid, lineThickness = 0.5), Text(extent = {{-100, 40}, {100, 0}}, lineColor = {0, 0, 0}, textString = "%name"), Text(extent = {{-100, -50}, {100, -90}}, lineColor = {0, 0, 0}, textString = "V2.0")}),
    experiment(StartTime = 0, StopTime = 10, Tolerance = 1e-08, Interval = 0.001),
    uses(Modelica(version = "4.0.0")),
    __OpenModelica_commandLineOptions = "--allowNonStandardModelica=reinitInAlgorithms --numProcs=4",
    __OpenModelica_simulationFlags(s = "dassl", lv = "LOG_STDOUT,LOG_ASSERT,LOG_STATS", variableFilter = "voltage|rotorAngle|speed"),
    __OpenModelica_simulationOptions(outputFormat = "csv", variableFilter = "voltage|rotorAngle|speed"));
end SMIB_FMI_ME;