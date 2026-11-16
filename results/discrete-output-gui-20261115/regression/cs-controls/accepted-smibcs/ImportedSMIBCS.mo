within ;

block ImportedSMIBCS
  "SMIB with AVR/PSS and explicit FMI output signals"
  extends FMI.Internal.FMU;

  import FMI.FMI2.Types.*;
  import FMI.FMI2.Interfaces.*;
  import FMI.FMI2.Functions.*;

  parameter Modelica.Units.SI.Time communicationStepSize = 0.01 annotation(Dialog(tab="FMI", group="Parameters"));
  parameter FMI2Real B1_P_0 = 1e6 "Initial active power";
  parameter FMI2Real B1_Q_0 = 0.0 "Initial reactive power";
  parameter FMI2Real B1_V_b = 4e5 "Base voltage of the bus";
  parameter FMI2Real B1_angle_0 = 0.0 "Initial voltage angle";
  parameter FMI2Real B1_v_0 = 1.0 "Initial voltage magnitude";
  parameter FMI2Real B2_P_0 = 1e6 "Initial active power";
  parameter FMI2Real B2_Q_0 = 0.0 "Initial reactive power";
  parameter FMI2Real B2_V_b = 4e5 "Base voltage of the bus";
  parameter FMI2Real B2_angle_0 = 0.0 "Initial voltage angle";
  parameter FMI2Real B2_v_0 = 1.0 "Initial voltage magnitude";
  parameter FMI2Real B3_P_0 = 1e6 "Initial active power";
  parameter FMI2Real B3_Q_0 = 0.0 "Initial reactive power";
  parameter FMI2Real B3_V_b = 4e5 "Base voltage of the bus";
  parameter FMI2Real B3_angle_0 = 0.0 "Initial voltage angle";
  parameter FMI2Real B3_v_0 = 1.0 "Initial voltage magnitude";
  parameter FMI2Real G1_V_b = 4e5 "Base voltage of the bus";
  parameter FMI2Real G1_angle_0 = 0.494677176989155 "Initial voltage angle";
  parameter FMI2Real G1_avr_K0 = 200.0 "regulator gain";
  parameter FMI2Real G1_avr_T1 = 1.0 "Regulator zero";
  parameter FMI2Real G1_avr_T2 = 1.0 "regulator pole";
  parameter FMI2Real G1_avr_Te = 1e-4 "Field circuit time constant";
  parameter FMI2Real G1_avr_Tr = 0.015 "Measurement time constant";
  parameter FMI2Real G1_avr_vfmax = 7.0;
  parameter FMI2Real G1_avr_vfmin = -6.4;
  parameter FMI2Real G1_machine_M = 7.0 "Mechanical starting time, 2H [Ws/VA]";
  parameter FMI2Real G1_machine_Sn = 2.22e9 "Power rating";
  parameter FMI2Real G1_machine_T1d0 = 8.0 "d-axis open circuit transient time constant";
  parameter FMI2Real G1_machine_T1q0 = 1.0 "q-axis open circuit transient time constant";
  parameter FMI2Real G1_machine_T2d0 = 0.03 "d-axis open circuit sub-transient time constant";
  parameter FMI2Real G1_machine_T2q0 = 0.07 "q-axis open circuit sub-transient time constant";
  parameter FMI2Real G1_machine_Taa = 0.0 "d-axis additional leakage time constant";
  parameter FMI2Real G1_machine_Vn = 4e5 "Voltage rating";
  parameter FMI2Real G1_machine_ra = 0.003 "Armature resistance";
  parameter FMI2Real G1_machine_x1d = 0.3 "d-axis transient reactance";
  parameter FMI2Real G1_machine_x1q = 0.65 "q-axis transient reactance";
  parameter FMI2Real G1_machine_x2d = 0.23 "d-axis sub-transient reactance";
  parameter FMI2Real G1_machine_x2q = 0.25 "q-axis sub-transient reactance";
  parameter FMI2Real G1_machine_xd = 1.81 "d-axis synchronous reactance";
  parameter FMI2Real G1_machine_xq = 1.76 "q-axis synchronous reactance";
  parameter FMI2Real G1_pss_Kw = 9.5 "Stabilizer gain [pu/pu]";
  parameter FMI2Real G1_pss_T1 = 0.154 "First stabilizer time constant";
  parameter FMI2Real G1_pss_T2 = 0.033 "Second stabilizer time constant";
  parameter FMI2Real G1_pss_T3 = 1.0 "Third stabilizer time constant";
  parameter FMI2Real G1_pss_T4 = 1.0 "Fourth stabilizer time constant";
  parameter FMI2Real G1_pss_Tw = 1.41 "Wash-out time constant";
  parameter FMI2Real G1_pss_derivativeLag_TF_a_2_ = 1.0 "Denominator coefficients of transfer function (e.g., 5*s+6 is specified as {5,6})";
  parameter FMI2Real G1_pss_derivativeLag_TF_b_2_ = 0.0 "Numerator coefficients of transfer function (e.g., 2*s+3 is specified as {2,3})";
  parameter FMI2Real G1_pss_derivativeLag_x_start = 0.0 "Start value of state variable";
  parameter FMI2Real G1_pss_derivativeLag_y_start = 0.0 "Output start value";
  parameter FMI2Real G1_pss_imLeadLag_K = 1.0 "Gain";
  parameter FMI2Real G1_pss_imLeadLag_TF_a_2_ = 1.0 "Denominator coefficients of transfer function (e.g., 5*s+6 is specified as {5,6})";
  parameter FMI2Real G1_pss_imLeadLag_x_start = 0.0 "Start value of state variable";
  parameter FMI2Real G1_pss_imLeadLag_y_start = 0.0 "Output start value";
  parameter FMI2Real G1_pss_imLeadLag1_K = 1.0 "Gain";
  parameter FMI2Real G1_pss_imLeadLag1_TF_a_2_ = 1.0 "Denominator coefficients of transfer function (e.g., 5*s+6 is specified as {5,6})";
  parameter FMI2Real G1_pss_imLeadLag1_x_start = 0.0 "Start value of state variable";
  parameter FMI2Real G1_pss_imLeadLag1_y_start = 0.0 "Output start value";
  parameter FMI2Real G1_pss_vsmax = 0.2 "Max stabilizer output signal";
  parameter FMI2Real G1_pss_vsmin = -0.2 "Min stabilizer output signal";
  parameter FMI2Real G1_v_0 = 1.0 "Initial voltage magnitude";
  parameter FMI2Real SysData_S_b = 2.22e9 "System base";
  parameter FMI2Real SysData_fn = 60.0 "System frequency";
  parameter FMI2Real fault_R = 0.0 "Resistance";
  parameter FMI2Real fault_X = 1e-5 "Reactance";
  parameter FMI2Real fault_t1 = 0.5 "Start time of the fault";
  parameter FMI2Real fault_t2 = 0.57 "End time of the fault";
  parameter FMI2Real infinite_bus_P_0 = 1e6 "Initial active power";
  parameter FMI2Real infinite_bus_Q_0 = 0.0 "Initial reactive power";
  parameter FMI2Real infinite_bus_V_b = 4e5 "Base voltage of the bus";
  parameter FMI2Real infinite_bus_angle_0 = 0.0 "Initial voltage angle";
  parameter FMI2Real infinite_bus_v_0 = 0.90081 "Initial voltage magnitude";
  parameter FMI2Real line_1_B = 0.0 "Shunt half susceptance";
  parameter FMI2Real line_1_G = 0.0 "Shunt half conductance";
  parameter FMI2Real line_1_R = 0.0 "Resistance";
  parameter FMI2Real line_1_X = 0.5 "Reactance";
  parameter FMI2Real line_1_t1 = 1e60;
  parameter FMI2Real line_1_t2 = 1e60;
  parameter FMI2Real line_2_B = 0.0 "Shunt half susceptance";
  parameter FMI2Real line_2_G = 0.0 "Shunt half conductance";
  parameter FMI2Real line_2_R = 0.0 "Resistance";
  parameter FMI2Real line_2_X = 0.93 "Reactance";
  parameter FMI2Real line_2_t1 = 0.57;
  parameter FMI2Real line_2_t2 = 100.0;
  parameter FMI2Real transformer_Sn = 2.22e9 "Power rating";
  parameter FMI2Real transformer_V_b = 4e5 "Sending end bus voltage";
  parameter FMI2Real transformer_Vn = 4e5 "Voltage rating";
  parameter FMI2Real transformer_m = 1.0 "Optional fixed tap ratio";
  parameter FMI2Real transformer_rT = 0.0 "Resistance(transformer base)";
  parameter FMI2Real transformer_xT = 0.15 "Reactance(transformer base)";
  parameter FMI2Boolean B1_displayPF = false "Display power flow:";
  parameter FMI2Boolean B2_displayPF = false "Display power flow:";
  parameter FMI2Boolean B3_displayPF = false "Display power flow:";
  parameter FMI2Boolean G1_displayPF = false "Display power flow:";
  parameter FMI2Boolean G1_machine_displayPF = false "Display power flow:";
  parameter FMI2Boolean infinite_bus_displayPF = false "Display power flow:";
  parameter FMI2Boolean line_1_displayPF = false "Display power flow results:";
  parameter FMI2Boolean line_2_displayPF = false "Display power flow results:";
  parameter FMI2Boolean transformer_displayPF = false "Display power flow results:";
  FMI2RealOutput rotorAngle "Generator rotor angle" annotation(Placement(transformation(extent={ { 150, 65 }, { 170, 85 } }), iconTransformation(extent={ { 150, 65 }, { 170, 85 } })));
  FMI2RealOutput speed "Generator rotor speed (per unit)" annotation(Placement(transformation(extent={ { 150, -10 }, { 170, 10 } }), iconTransformation(extent={ { 150, -10 }, { 170, 10 } })));
  FMI2RealOutput voltage "Generator bus voltage" annotation(Placement(transformation(extent={ { 150, -85 }, { 170, -65 } }), iconTransformation(extent={ { 150, -85 }, { 170, -65 } })));

initial algorithm

  FMI.Internal.loadFMU(
    instance=instance,
    unzipdir=Modelica.Utilities.Files.loadResource("modelica://ImportedSMIBCS/Resources/FMUs/8e8870d"),
    fmiVersion=2,
    modelIdentifier="SMIB_DUAL",
    instanceName=getInstanceName(),
    interfaceType=1,
    instantiationToken="{a7f8b482-4419-4c74-88cd-0b38d6a71c85}",
    visible=visible,
    loggingOn=loggingOn,
    logFMICalls=logFMICalls,
    logToFile=logToFile,
    logFile=logFile,
    copyPlatformBinary=false);

  FMI.Internal.Logging.logMessages(instance);

  startTime := time;

  FMI2SetReal(instance, valueReferences={ 103 }, nValues=1, values={ B1_P_0 });
  FMI2SetReal(instance, valueReferences={ 104 }, nValues=1, values={ B1_Q_0 });
  FMI2SetReal(instance, valueReferences={ 106 }, nValues=1, values={ B1_V_b });
  FMI2SetReal(instance, valueReferences={ 107 }, nValues=1, values={ B1_angle_0 });
  FMI2SetReal(instance, valueReferences={ 109 }, nValues=1, values={ B1_v_0 });
  FMI2SetReal(instance, valueReferences={ 110 }, nValues=1, values={ B2_P_0 });
  FMI2SetReal(instance, valueReferences={ 111 }, nValues=1, values={ B2_Q_0 });
  FMI2SetReal(instance, valueReferences={ 113 }, nValues=1, values={ B2_V_b });
  FMI2SetReal(instance, valueReferences={ 114 }, nValues=1, values={ B2_angle_0 });
  FMI2SetReal(instance, valueReferences={ 116 }, nValues=1, values={ B2_v_0 });
  FMI2SetReal(instance, valueReferences={ 117 }, nValues=1, values={ B3_P_0 });
  FMI2SetReal(instance, valueReferences={ 118 }, nValues=1, values={ B3_Q_0 });
  FMI2SetReal(instance, valueReferences={ 120 }, nValues=1, values={ B3_V_b });
  FMI2SetReal(instance, valueReferences={ 121 }, nValues=1, values={ B3_angle_0 });
  FMI2SetReal(instance, valueReferences={ 123 }, nValues=1, values={ B3_v_0 });
  FMI2SetReal(instance, valueReferences={ 127 }, nValues=1, values={ G1_V_b });
  FMI2SetReal(instance, valueReferences={ 128 }, nValues=1, values={ G1_angle_0 });
  FMI2SetReal(instance, valueReferences={ 129 }, nValues=1, values={ G1_avr_K0 });
  FMI2SetReal(instance, valueReferences={ 130 }, nValues=1, values={ G1_avr_T1 });
  FMI2SetReal(instance, valueReferences={ 131 }, nValues=1, values={ G1_avr_T2 });
  FMI2SetReal(instance, valueReferences={ 132 }, nValues=1, values={ G1_avr_Te });
  FMI2SetReal(instance, valueReferences={ 133 }, nValues=1, values={ G1_avr_Tr });
  FMI2SetReal(instance, valueReferences={ 137 }, nValues=1, values={ G1_avr_vfmax });
  FMI2SetReal(instance, valueReferences={ 138 }, nValues=1, values={ G1_avr_vfmin });
  FMI2SetReal(instance, valueReferences={ 149 }, nValues=1, values={ G1_machine_M });
  FMI2SetReal(instance, valueReferences={ 156 }, nValues=1, values={ G1_machine_Sn });
  FMI2SetReal(instance, valueReferences={ 157 }, nValues=1, values={ G1_machine_T1d0 });
  FMI2SetReal(instance, valueReferences={ 158 }, nValues=1, values={ G1_machine_T1q0 });
  FMI2SetReal(instance, valueReferences={ 159 }, nValues=1, values={ G1_machine_T2d0 });
  FMI2SetReal(instance, valueReferences={ 160 }, nValues=1, values={ G1_machine_T2q0 });
  FMI2SetReal(instance, valueReferences={ 161 }, nValues=1, values={ G1_machine_Taa });
  FMI2SetReal(instance, valueReferences={ 166 }, nValues=1, values={ G1_machine_Vn });
  FMI2SetReal(instance, valueReferences={ 186 }, nValues=1, values={ G1_machine_ra });
  FMI2SetReal(instance, valueReferences={ 195 }, nValues=1, values={ G1_machine_x1d });
  FMI2SetReal(instance, valueReferences={ 196 }, nValues=1, values={ G1_machine_x1q });
  FMI2SetReal(instance, valueReferences={ 197 }, nValues=1, values={ G1_machine_x2d });
  FMI2SetReal(instance, valueReferences={ 198 }, nValues=1, values={ G1_machine_x2q });
  FMI2SetReal(instance, valueReferences={ 199 }, nValues=1, values={ G1_machine_xd });
  FMI2SetReal(instance, valueReferences={ 200 }, nValues=1, values={ G1_machine_xq });
  FMI2SetReal(instance, valueReferences={ 202 }, nValues=1, values={ G1_pss_Kw });
  FMI2SetReal(instance, valueReferences={ 203 }, nValues=1, values={ G1_pss_T1 });
  FMI2SetReal(instance, valueReferences={ 204 }, nValues=1, values={ G1_pss_T2 });
  FMI2SetReal(instance, valueReferences={ 205 }, nValues=1, values={ G1_pss_T3 });
  FMI2SetReal(instance, valueReferences={ 206 }, nValues=1, values={ G1_pss_T4 });
  FMI2SetReal(instance, valueReferences={ 207 }, nValues=1, values={ G1_pss_Tw });
  FMI2SetReal(instance, valueReferences={ 212 }, nValues=1, values={ G1_pss_derivativeLag_TF_a_2_ });
  FMI2SetReal(instance, valueReferences={ 215 }, nValues=1, values={ G1_pss_derivativeLag_TF_b_2_ });
  FMI2SetReal(instance, valueReferences={ 223 }, nValues=1, values={ G1_pss_derivativeLag_x_start });
  FMI2SetReal(instance, valueReferences={ 224 }, nValues=1, values={ G1_pss_derivativeLag_y_start });
  FMI2SetReal(instance, valueReferences={ 225 }, nValues=1, values={ G1_pss_imLeadLag_K });
  FMI2SetReal(instance, valueReferences={ 230 }, nValues=1, values={ G1_pss_imLeadLag_TF_a_2_ });
  FMI2SetReal(instance, valueReferences={ 241 }, nValues=1, values={ G1_pss_imLeadLag_x_start });
  FMI2SetReal(instance, valueReferences={ 242 }, nValues=1, values={ G1_pss_imLeadLag_y_start });
  FMI2SetReal(instance, valueReferences={ 243 }, nValues=1, values={ G1_pss_imLeadLag1_K });
  FMI2SetReal(instance, valueReferences={ 248 }, nValues=1, values={ G1_pss_imLeadLag1_TF_a_2_ });
  FMI2SetReal(instance, valueReferences={ 259 }, nValues=1, values={ G1_pss_imLeadLag1_x_start });
  FMI2SetReal(instance, valueReferences={ 260 }, nValues=1, values={ G1_pss_imLeadLag1_y_start });
  FMI2SetReal(instance, valueReferences={ 263 }, nValues=1, values={ G1_pss_vsmax });
  FMI2SetReal(instance, valueReferences={ 264 }, nValues=1, values={ G1_pss_vsmin });
  FMI2SetReal(instance, valueReferences={ 265 }, nValues=1, values={ G1_v_0 });
  FMI2SetReal(instance, valueReferences={ 267 }, nValues=1, values={ SysData_S_b });
  FMI2SetReal(instance, valueReferences={ 268 }, nValues=1, values={ SysData_fn });
  FMI2SetReal(instance, valueReferences={ 269 }, nValues=1, values={ fault_R });
  FMI2SetReal(instance, valueReferences={ 270 }, nValues=1, values={ fault_X });
  FMI2SetReal(instance, valueReferences={ 271 }, nValues=1, values={ fault_t1 });
  FMI2SetReal(instance, valueReferences={ 272 }, nValues=1, values={ fault_t2 });
  FMI2SetReal(instance, valueReferences={ 273 }, nValues=1, values={ infinite_bus_P_0 });
  FMI2SetReal(instance, valueReferences={ 274 }, nValues=1, values={ infinite_bus_Q_0 });
  FMI2SetReal(instance, valueReferences={ 276 }, nValues=1, values={ infinite_bus_V_b });
  FMI2SetReal(instance, valueReferences={ 277 }, nValues=1, values={ infinite_bus_angle_0 });
  FMI2SetReal(instance, valueReferences={ 279 }, nValues=1, values={ infinite_bus_v_0 });
  FMI2SetReal(instance, valueReferences={ 280 }, nValues=1, values={ line_1_B });
  FMI2SetReal(instance, valueReferences={ 281 }, nValues=1, values={ line_1_G });
  FMI2SetReal(instance, valueReferences={ 282 }, nValues=1, values={ line_1_R });
  FMI2SetReal(instance, valueReferences={ 284 }, nValues=1, values={ line_1_X });
  FMI2SetReal(instance, valueReferences={ 289 }, nValues=1, values={ line_1_t1 });
  FMI2SetReal(instance, valueReferences={ 290 }, nValues=1, values={ line_1_t2 });
  FMI2SetReal(instance, valueReferences={ 291 }, nValues=1, values={ line_2_B });
  FMI2SetReal(instance, valueReferences={ 292 }, nValues=1, values={ line_2_G });
  FMI2SetReal(instance, valueReferences={ 293 }, nValues=1, values={ line_2_R });
  FMI2SetReal(instance, valueReferences={ 295 }, nValues=1, values={ line_2_X });
  FMI2SetReal(instance, valueReferences={ 300 }, nValues=1, values={ line_2_t1 });
  FMI2SetReal(instance, valueReferences={ 301 }, nValues=1, values={ line_2_t2 });
  FMI2SetReal(instance, valueReferences={ 303 }, nValues=1, values={ transformer_Sn });
  FMI2SetReal(instance, valueReferences={ 304 }, nValues=1, values={ transformer_V_b });
  FMI2SetReal(instance, valueReferences={ 305 }, nValues=1, values={ transformer_Vn });
  FMI2SetReal(instance, valueReferences={ 308 }, nValues=1, values={ transformer_m });
  FMI2SetReal(instance, valueReferences={ 310 }, nValues=1, values={ transformer_rT });
  FMI2SetReal(instance, valueReferences={ 312 }, nValues=1, values={ transformer_xT });
  FMI2SetBoolean(instance, valueReferences={ 0 }, nValues=1, values={ B1_displayPF });
  FMI2SetBoolean(instance, valueReferences={ 9 }, nValues=1, values={ B2_displayPF });
  FMI2SetBoolean(instance, valueReferences={ 18 }, nValues=1, values={ B3_displayPF });
  FMI2SetBoolean(instance, valueReferences={ 28 }, nValues=1, values={ G1_displayPF });
  FMI2SetBoolean(instance, valueReferences={ 37 }, nValues=1, values={ G1_machine_displayPF });
  FMI2SetBoolean(instance, valueReferences={ 48 }, nValues=1, values={ infinite_bus_displayPF });
  FMI2SetBoolean(instance, valueReferences={ 57 }, nValues=1, values={ line_1_displayPF });
  FMI2SetBoolean(instance, valueReferences={ 58 }, nValues=1, values={ line_2_displayPF });
  FMI2SetBoolean(instance, valueReferences={ 59 }, nValues=1, values={ transformer_displayPF });

  FMI2SetupExperiment(instance,
    toleranceDefined=tolerance > 0.0,
    tolerance=tolerance,
    startTime=startTime,
    stopTimeDefined=stopTime < Modelica.Constants.inf,
    stopTime=stopTime);

  FMI2EnterInitializationMode(instance);

  FMI2ExitInitializationMode(instance);

algorithm

  when sample(startTime, communicationStepSize) then

    if time >= startTime + communicationStepSize then
      FMI2DoStep(instance,
        currentCommunicationPoint=time - communicationStepSize,
        communicationStepSize=communicationStepSize,
        noSetFMUStatePriorToCurrentPoint=true);
    end if;

    rotorAngle := FMI2GetReal(instance, valueReference=90);
    speed := FMI2GetReal(instance, valueReference=91);
    voltage := FMI2GetReal(instance, valueReference=102);

  end when;

annotation (
    Icon(
      coordinateSystem(preserveAspectRatio=false, extent={ { -150, -150 }, { 150, 150 } }),
      graphics={
        Rectangle(
          extent={ { -150, -150 }, { 150, 150 } },
          lineColor={0, 0, 127},
          fillColor={255, 255, 255},
          fillPattern=FillPattern.Solid
        ),
        Bitmap(
          visible=not showLabels,
          extent={ {-90, -90}, {90, 90} },
          fileName="modelica://FMI/Resources/Images/FMU_bare.svg"
        ),
        Text(extent={ { 140, 65 }, { 140, 85 } }, textColor={0,0,0}, textString="rotorAngle", horizontalAlignment=TextAlignment.Right, visible=showLabels),
        Text(extent={ { 140, -10 }, { 140, 10 } }, textColor={0,0,0}, textString="speed", horizontalAlignment=TextAlignment.Right, visible=showLabels),
        Text(extent={ { 140, -85 }, { 140, -65 } }, textColor={0,0,0}, textString="voltage", horizontalAlignment=TextAlignment.Right, visible=showLabels),
        Text(
          extent={ {0, 200 }, {0, 160 } },
          textString="%name",
          textColor={0,0,255}
        )
      }
    ),
    Diagram(coordinateSystem(preserveAspectRatio=false, extent={ { -150, -150 }, { 150, 150 } })),
    experiment(StopTime=10.0),
    uses(FMI(version="0.0.11")),
    Documentation(info="<html><p>For more information open the FMU's <a href=\"modelica://ImportedSMIBCS/Resources/FMUs/8e8870d/documentation/index.html\">original documentation</a>.</p></html>")
  );

end ImportedSMIBCS;