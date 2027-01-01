
ClusterId=1
JobPrio=0
MinHosts=1
UserLog="/home/kenza/Projet_HPC/htcondor/exercice1/logs/somme_1.log"
ExitBySignal=false
CommittedSlotTime=0
CumulativeSuspensionTime=0
TransferInput="somme.py"
NumSystemHolds=0
NumRestarts=0
JobUniverse=5
CumulativeSlotTime=0
ExecutableSize=7827
CommittedSuspensionTime=0
MyType="Job"
NumJobCompletions=0
LastSuspensionTime=0
EnteredCurrentStatus=1798682126
Rank=0.0
ShouldTransferFiles="YES"
DiskUsage=7828
NumCkpts=0
RemoteWallClockTime=0.0
In="/dev/null"
CumulativeRemoteUserCpu=0.0
JobSubmitMethod=0
Err="errors/somme_1.0.err"
CondorPlatform="$CondorPlatform: X86_64-Ubuntu_24.04 $"
CurrentHosts=0
CommittedTime=0
Owner=undefined
Out="outputs/somme_1.0.out"
RequestDisk=10240
RemoteUserCpu=0.0
CumulativeRemoteSysCpu=0.0
Args="somme.py 100000"
ExitStatus=0
CondorVersion="$CondorVersion: 23.4.0 2026-12-23 $"
MaxHosts=1
TransferExecutable=false
QDate=1798682126
Requirements=(TARGET.Arch == "X86_64") && (TARGET.OpSys == "LINUX") && (TARGET.Disk >= RequestDisk) && (TARGET.Memory >= RequestMemory) && (TARGET.HasFileTransfer)
TargetType="Machine"
Cmd="/usr/bin/python3"
RemoteSysCpu=0.0
ImageSize=7827
TotalSuspensions=0
TransferIn=false
StreamOut=false
WhenToTransferOutput="ON_EXIT"
JobNotification=0
Iwd="/home/kenza/Projet_HPC/htcondor/exercice1"
StreamErr=false
NumJobStarts=0
LeaveJobInQueue=false
Environment=""
RequestMemory=128
JobLeaseDuration=2400
RequestCpus=1
TransferInputSizeMB=7
ProcId=0
JobStatus=1

ProcId=1
JobStatus=1
Err="errors/somme_1.1.err"
Out="outputs/somme_1.1.out"
Args="somme.py 200000"

ProcId=2
JobStatus=1
Err="errors/somme_1.2.err"
Out="outputs/somme_1.2.out"
Args="somme.py 300000"

ProcId=3
JobStatus=1
Err="errors/somme_1.3.err"
Out="outputs/somme_1.3.out"
Args="somme.py 400000"

ProcId=4
JobStatus=1
Err="errors/somme_1.4.err"
Out="outputs/somme_1.4.out"
Args="somme.py 500000"

ProcId=5
JobStatus=1
Err="errors/somme_1.5.err"
Out="outputs/somme_1.5.out"
Args="somme.py 600000"

ProcId=6
JobStatus=1
Err="errors/somme_1.6.err"
Out="outputs/somme_1.6.out"
Args="somme.py 700000"

ProcId=7
JobStatus=1
Err="errors/somme_1.7.err"
Out="outputs/somme_1.7.out"
Args="somme.py 800000"

ProcId=8
JobStatus=1
Err="errors/somme_1.8.err"
Out="outputs/somme_1.8.out"
Args="somme.py 900000"

ProcId=9
JobStatus=1
Err="errors/somme_1.9.err"
Out="outputs/somme_1.9.out"
Args="somme.py 1000000"
