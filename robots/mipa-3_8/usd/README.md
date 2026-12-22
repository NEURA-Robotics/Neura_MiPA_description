# MiPA 3.8 in Isaac Sim

USD (Universal Scene Description) is the scene format NVIDIA Isaac Sim loads, so this folder is
specific to Isaac Sim. It holds what you need to simulate MiPA 3.8 there: the robot as a layered USD
package, an interface layer with its `payloads/`, and a ROS 2 layer that serves its topics. The
measured parameters of its cameras are in `../calibration/cameras/`, and its URDF is
`../mipa-3_8_sim.urdf` ([The URDF](#the-urdf)). NEURA generates these files together; do not edit
them by hand ([Updating](#updating)).

- **Versions:** Isaac Sim 6.2. ROS 2 Jazzy for the ROS layer.

## Files

| File | Contents |
|---|---|
| `mipa-3_8.usda` | The robot interface layer (Asset Structure 3.0). Keep `payloads/` beside it. |
| `payloads/` | The robot's base, robot schema, geometry, material, physics, and sensor layers. |
| `mipa-3_8_ros.usda` | The ROS 2 layer. References `./mipa-3_8.usda` and adds the action graphs. |
| `.thumbs/256x256/mipa-3_8.usda.png` | The thumbnail Isaac Sim's content browser shows for `mipa-3_8.usda`. |
| `../calibration/cameras/<type>.yaml` | The ROS `camera_info` of each camera type, shared by the cameras of that type. |

The meshes, `payloads/geometries.usd`, are stored with Git LFS; run `git lfs pull` after cloning.
The `.usda` layers are plain text.

### The USD

- **Stage:** the default primitive (prim) is `/mipa`, Z up, in metres. The robot faces +X, the
  front, with +Y to its left, as in the URDF. It stands on the plane through the origin of the prim it
  is referenced at.
- **Meshes:** embedded in `payloads/geometries.usd`, so the USD opens without this package's mesh
  files. Visual meshes keep their material colours but no textures. No mesh is instanced.
- **Links:** fixed joints are merged, so only the links that move are rigid bodies, and a link joined
  to its parent by a fixed joint, such as `base_link` or a camera link, has no prim of its own. The
  URDF keeps the full tree, which `robot_state_publisher` publishes on `/tf`.
- **Physics:** one articulation with the URDF's joint limits, self-collision off. The four drive
  wheels are velocity-driven, collide as spheres fitted to their tread, and take a limit of
  20 N·m and 30 rad/s where the URDF gives none. Every other joint is position-driven. The mimic
  finger joints have no drive and follow their source joint at the URDF `<mimic>` ratio. Colliders
  have a wheel or a body physics material. The drive gains hold the robot steady; they are not
  tuned against hardware.
- **Asset info:** `/mipa` has `assetInfo` with the robot's name, a description, and as its
  version the commit of its meshes, and the `wikidata_qcode` semantic
  label `Q11012` (robot).
- **Cameras:** the optical frame of each camera in [Cameras](#cameras) is an Xform below the nearest
  rigid-body link above the camera's link, at the URDF's fixed transform, with a `camera` prim that
  has the camera's intrinsics and, for a measured lens, the lens: OpenCV fisheye for
  `equidistant`, OpenCV pinhole for `plumb_bob` and `rational_polynomial`. A USD camera
  looks along its -Z with +Y up, so the prim is turned half a turn about X from the optical frame.
  Each prim also has `OmniSensorAPI` with `omni:sensor:tickRate` at the camera's frame rate, 30 Hz
  of simulation time, which RTX renders it at.
- **Render products:** each simulated camera has one at `/mipa/Render/<camera>`, at the camera's
  resolution, with an `LdrColor` render var.
- **Not included:** a physics scene, a floor, and lights. The stage you reference the robot into
  provides them.

### The ROS layer

`mipa-3_8_ros.usda` references `./mipa-3_8.usda`, so keep it beside `mipa-3_8.usda` and
`payloads/`. It adds action
graphs under `/mipa/ROS`, which target prims inside the robot and so work wherever the layer is
referenced. They run while the timeline plays, once per app update.

It publishes:

| Topic | Type | Rate | Contents |
|---|---|---|---|
| `/clock` | `rosgraph_msgs/Clock` | every update | Simulation time |
| `/isaac_joint_states` | `sensor_msgs/JointState` | every update | `name`, `position`, `velocity`, `effort` of all 55 movable joints, the mimic joints included |
| `/odom` | `nav_msgs/Odometry` | every update | Chassis pose and twist. Frame `odom`, child `base_footprint` |
| `/tf` | `tf2_msgs/TFMessage` | every update | `map` to `odom` to `base_footprint` |
| `/<camera>/color/image_raw` | `sensor_msgs/Image` | 30 Hz of simulation time | `rgb8`, at the camera's resolution |
| `/<camera>/color/camera_info` | `sensor_msgs/CameraInfo` | 30 Hz of simulation time | Frame `<camera>_color_optical_frame` |

It subscribes to the commands below. Isaac matches joints by name, so a message can name a subset;
the joints it leaves out keep their last target. Positions are radians, and metres on
`slide_joint`. Velocities are rad/s.

| Topic | Type | Applies |
|---|---|---|
| `/torso/position_commands` | `sensor_msgs/JointState` | `position` of `slide_joint`, `l_joint1`, `l_joint2`, `l_joint3`, `l_joint4`, `l_joint5`, `l_joint6`, `l_joint7`, `r_joint1`, `r_joint2`, `r_joint3`, `r_joint4`, `r_joint5`, `r_joint6`, `r_joint7` |
| `/right_hand_controller/position_commands` | `sensor_msgs/JointState` | `position` of `right_index_finger_proximal`, `right_middle_finger_proximal`, `right_pinky_finger_proximal`, `right_ring_finger_proximal`, `right_thumb_finger_proximal_yaw`, `right_thumb_finger_proximal_pitch` |
| `/left_hand_controller/position_commands` | `sensor_msgs/JointState` | `position` of `left_index_finger_proximal`, `left_middle_finger_proximal`, `left_pinky_finger_proximal`, `left_ring_finger_proximal`, `left_thumb_finger_proximal_yaw`, `left_thumb_finger_proximal_pitch` |
| `/swerve/steering_commands` | `sensor_msgs/JointState` | `position` of `LFwheel_rojoint`, `RFwheel_rojoint`, `LBwheel_rojoint`, `RBwheel_rojoint` |
| `/swerve/wheel_commands` | `sensor_msgs/JointState` | `velocity` of `LFwheel_joint`, `RFwheel_joint`, `LBwheel_joint`, `RBwheel_joint` |

The camera topics and their QoS are in [Cameras](#cameras). The other topics use the default QoS
of Isaac Sim's ROS 2 bridge: reliable, keep last 10, volatile.

### The URDF

`../mipa-3_8_sim.urdf` is the robot the USD was converted from, with the same links, joints, and
`ros2_control` hardware, names included. "The URDF" in this README is that file. It holds:

- the camera frames of `../camera_extrinsics.urdf.xacro`, among them the optical frame
  `<camera>_color_optical_frame` of every camera, fixed below the camera's link, in the ROS optical
  convention: +Z along the view, +X to the right of the image, +Y down;
- the `ros2_control` `TopicBasedSystem` hardware of `../isaac.ros2_control.urdf.xacro`, whose
  command topics the ROS layer subscribes to and whose joint state topic is `/isaac_joint_states`.

Its mesh paths are `package://neura_mipa_description/...`, which RViz and MoveIt resolve once the
package is built and sourced.

## What the ROS side still needs

The ROS layer holds what Isaac itself publishes and subscribes to. Three ROS 2 processes have to run
beside it, because no USD file can hold them:

- **`robot_state_publisher`**, with `../mipa-3_8_sim.urdf` as `robot_description`, `use_sim_time`
  true, and `joint_states` remapped to `/isaac_joint_states`. It publishes the link tree below
  `base_footprint` on `/tf`, and the fixed joints, the camera optical frames among them, on
  `/tf_static`. Without it there is no `/tf_static`, and no frame the camera images name.
- **A swerve drive node**, which turns `/cmd_vel` (`geometry_msgs/Twist`: `linear.x`, `linear.y`,
  `angular.z`) into `/swerve/steering_commands` and `/swerve/wheel_commands`, from the wheel
  geometry in the URDF. Without it nothing subscribes to `/cmd_vel`.
- **image_transport republishers**, one per camera with a JPEG topic in [Cameras](#cameras), from
  `/<camera>/color/image_raw` to `/<camera>/color/image_raw/compressed`. Without them there are no
  JPEG topics.

Also outside these files: the stage around the robot (a physics scene, a floor, and lights), and the
controllers and MoveIt. The URDF's `TopicBasedSystem` hardware
([topic_based_ros2_control](https://github.com/PickNikRobotics/topic_based_ros2_control))
publishes the position commands above and reads `/isaac_joint_states`.

## USD only, without ROS

1. **Isaac Sim 6.2**, with the lens extension `omni.usd.schema.omni_lens_distortion` enabled when
   Kit starts, for example `--enable omni.usd.schema.omni_lens_distortion` in the `extra_args` of
   `SimulationApp`. Kit registers the lens schemas only at start. Without them the lenses render
   as plain pinholes.
2. **Headless,** enable camera rendering. Isaac Lab does it with `--enable_cameras`.
3. **Isaac Lab:** set the setting `/physics/fabricUpdateTransformations` to true. Lab's experience
   turns it off, and the viewport then shows the robot frozen while physics moves it. Also pass
   `--/rtx/hydra/supportMultiTickRate=true --/rtx/rendering/perSensorTickTlas=true` when Kit
   starts. Isaac Sim's own apps, `SimulationApp`'s default among them, set both, but Lab's
   experiences leave them out, and every camera then renders on every app update instead of at
   its tick rate.
4. **Stage:** Z up and metres, a physics scene, a floor with collision, and lights. Then reference
   `mipa-3_8.usda`, for example at `/World/mipa`, and play the timeline:

   ```python
   import omni.timeline
   import omni.usd
   from pxr import Gf, UsdGeom, UsdLux, UsdPhysics

   stage = omni.usd.get_context().get_stage()
   UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
   UsdGeom.SetStageMetersPerUnit(stage, 1.0)
   scene = UsdPhysics.Scene.Define(stage, "/World/physicsScene")
   scene.CreateGravityDirectionAttr(Gf.Vec3f(0.0, 0.0, -1.0))
   scene.CreateGravityMagnitudeAttr(9.81)
   floor = UsdGeom.Cube.Define(stage, "/World/floor")
   floor.CreateSizeAttr(1.0)
   floor.AddTranslateOp().Set(Gf.Vec3d(0.0, 0.0, -0.05))
   floor.AddScaleOp().Set(Gf.Vec3f(20.0, 20.0, 0.1))
   UsdPhysics.CollisionAPI.Apply(floor.GetPrim())
   UsdLux.DomeLight.Define(stage, "/World/dome").CreateIntensityAttr(800.0)
   robot = UsdGeom.Xform.Define(stage, "/World/mipa")
   robot.GetPrim().GetReferences().AddReference("/path/to/mipa-3_8.usda")
   omni.timeline.get_timeline_interface().play()
   ```

5. **Reading images:** a render product in the USD renders only once a renderer is attached to it.
   The ROS layer's camera graphs attach one. Without them, attach it yourself, for example with
   Replicator (`omni.replicator.core`):

   ```python
   import omni.replicator.core as rep

   product = "/World/mipa/Render/left_arm_cam"
   rep.vp_manager.attach_hydra_texture(product)
   rgb = rep.AnnotatorRegistry.get_annotator("rgb")
   rgb.attach([product])
   # After a few app updates, rgb.get_data() is a height x width x 4 uint8 array.
   ```

   A camera that is not simulated has no render product. Create one on its `camera` prim, under
   `<camera>_color_optical_frame`, at the resolution in [Cameras](#cameras): another aspect ratio
   changes its field of view. A camera you add by hand on an optical frame needs the same half turn
   about X as the baked ones.

## With the ROS layer

1. Do the USD-only steps, and also enable `isaacsim.ros2.bridge` and
   `isaacsim.sensors.physics.nodes` when Kit starts. The graphs use nodes from both.
2. Isaac's bundled ROS 2 Jazzy libraries are enough; the Isaac process needs no ROS install. Its
   `ROS_DOMAIN_ID`, `RMW_IMPLEMENTATION`, and DDS configuration, such as `CYCLONEDDS_URI`, have to
   match the other ROS nodes, or they do not see each other.
3. Reference `mipa-3_8_ros.usda` in place of `mipa-3_8.usda`, with `mipa-3_8.usda` and
   `payloads/` beside it, and play.
4. The cameras publish each frame they render, at their tick rate of 30 Hz of simulation time, and
   the other topics once per app update.
5. Start the three processes in [What the ROS side still needs](#what-the-ros-side-still-needs).

## Cameras

These cameras are simulated, each with a render product and the topics above. The resolution is
what the USD camera renders and publishes. "Measured" lists the values that come from measured
cameras: the intrinsics and lens of the camera type's file in
[Camera information](#camera-information). The other intrinsics are the ideal values of the camera
type. The mounts are the URDF's camera frames, from `../camera_extrinsics.urdf.xacro`, which says
which of them are measured.

| Camera | Link | Type | Resolution | Lens | Measured | `image_raw` QoS | `camera_info` QoS | JPEG topic |
|---|---|---|---|---|---|---|---|---|
| `left_arm_cam` | `left_arm_cam_link` | `fisheye_shf5g` | 640x480 | OpenCV fisheye | intrinsics, lens | best effort, depth 5 | reliable, depth 10 | yes |
| `right_arm_cam` | `right_arm_cam_link` | `fisheye_shf5g` | 640x480 | OpenCV fisheye | intrinsics, lens | best effort, depth 5 | reliable, depth 10 | yes |
| `front_upper_cam` | `front_upper_cam_link` | `orbbec_335lg` | 640x480 | OpenCV pinhole, `rational_polynomial` | intrinsics, lens | reliable, depth 10 | reliable, depth 10 | yes |
| `front_lower_cam` | `front_lower_cam_link` | `orbbec_335lg` | 640x480 | OpenCV pinhole, `rational_polynomial` | intrinsics, lens | reliable, depth 10 | reliable, depth 10 | yes |

The URDF and the USD also hold the optical frame and a `camera` prim, without a render product, of
`left_upper_cam`, `left_lower_cam`, `right_upper_cam`, `right_lower_cam`.

A camera calibrated at another resolution keeps its field of view in the render: its calibrated
image is scaled until it covers the rendered resolution and cropped around its centre, and its
intrinsics with it.

### Camera information

`../calibration/cameras/<type>.yaml` holds the ROS `camera_info` of each camera type, which every
camera of that type uses. It is the mean of every unit of that type measured on a MiPA, at the
sensor's native orientation and the resolution it was calibrated at, which can differ from the
rendered one. The units of a type differ by about 1% in focal length and a few pixels in principal
point, so a given robot's cameras differ slightly. "Units" counts the cameras averaged, and
"Cameras" lists this robot's cameras of the type, with the clockwise turn of a camera's image from
the native one:

| File | Resolution | Distortion | Units | Cameras |
|---|---|---|---|---|
| `../calibration/cameras/orbbec_335lg.yaml` | 640x480 | `rational_polynomial` | 7 | `front_upper_cam` (180°), `front_lower_cam` (180°), `left_upper_cam` (180°), `left_lower_cam` (270°), `right_upper_cam`, `right_lower_cam` (270°) |
| `../calibration/cameras/fisheye_shf5g.yaml` | 2560x1984 | `equidistant` | 2 | `left_arm_cam`, `right_arm_cam` |

`K` and `D` are the mean, `R` is the identity, and `P` is `K` with a zero fourth column. NEURA keys
follow, which ROS camera_info parsers ignore: `measured`, the cameras averaged, and `cameras`, this
robot's cameras of the type, each with `frame_id`, its optical frame in the URDF, `ros_topic`, the
raw image topic the ROS layer publishes when the camera is simulated, and `rotation`. A camera
turned by 90 or 270 degrees swaps width and height, and its `K` and the tangential coefficients
`p1` and `p2` turn with the image: a 90-degree clockwise turn maps pixel (u, v) of a W x H image to
(H - 1 - v, u). The mount of each camera is the fixed transform from its link to its optical frame
in the URDF.

## Known limits

- **Isaac's `camera_info`.** It reports `fx` in place of `fy`, and the principal point at the image
  centre. The render uses the camera type's values, and `../calibration/cameras/` has them at the
  calibration resolution.
- **Fisheye corners.** A fisheye renders only inside its image circle, so the image corners come out
  light grey.
- **Camera rate.** The cameras render at their tick rate only with multi-tick rendering on, which
  Isaac Sim's own apps have and Isaac Lab's need passed in ([USD only](#usd-only-without-ros),
  step 3). Without it, every camera renders and publishes on every app update.
- **Color only.** No depth images or point clouds.

## Updating

The USD, the ROS layer, and the camera files are generated by NEURA from `../mipa-3_8_sim.urdf` and
regenerated together when the robot changes. Report a problem with them in an issue rather than
editing them by hand.
